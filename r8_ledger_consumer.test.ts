import amqp from 'amqplib';
import pg from 'pg';
import { describe, it, expect } from 'vitest';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { Credit, LedgerConsumer, publishCredit } from './r8_ledger_consumer';

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function waitUntil(check: () => Promise<boolean>): Promise<void> {
  for (let i = 0; i < 200; i++) {
    if (await check()) return;
    await sleep(50);
  }
  throw new Error('condition not reached in time');
}

function credit(messageId: string, account: string, amount: number): Credit {
  return { messageId, account, amount };
}

async function withDb<T>(fn: (db: pg.Client) => Promise<T>): Promise<T> {
  const db = new pg.Client({ connectionString: DATABASE_URL });
  await db.connect();
  try {
    return await fn(db);
  } finally {
    await db.end();
  }
}

async function rawSend(queue: string, bodies: string[]): Promise<void> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createConfirmChannel();
    await ch.assertQueue(queue, { durable: true });
    for (const b of bodies) {
      ch.sendToQueue(queue, Buffer.from(b));
    }
    await ch.waitForConfirms();
    await ch.close();
  } finally {
    await conn.close();
  }
}

async function takeRaw(queue: string): Promise<string | null> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createChannel();
    await ch.assertQueue(queue, { durable: true });
    const m = await ch.get(queue, { noAck: true });
    await ch.close();
    return m ? m.content.toString('utf8') : null;
  } finally {
    await conn.close();
  }
}

async function startConsumer(queue: string): Promise<LedgerConsumer> {
  const c = new LedgerConsumer(DATABASE_URL, AMQP_URL, queue);
  await c.init();
  await c.start();
  return c;
}

async function restoreHidden(): Promise<void> {
  await withDb(async (db) => {
    const r = await db.query(`SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND right(tablename, 6) = '_gizli'`);
    for (const row of r.rows) {
      const t: string = row.tablename;
      await db.query(`ALTER TABLE "${t}" RENAME TO "${t.slice(0, -6)}"`);
    }
  });
}

describe('publishCredit', () => {
  it('publishCredit mesajı JSON olarak kuyruğa gönderir', async () => {
    const q = 'r8_pub_json';
    const msg = credit('pj-1', 'pj_acc', 4);
    await publishCredit(AMQP_URL, q, msg);
    const text = await takeRaw(q);
    expect(text).not.toBeNull();
    expect(JSON.parse(text ?? '')).toEqual(msg);
  });

  it('publishCredit kuyruğu kalıcı (durable) olarak oluşturur', async () => {
    const q = 'r8_pub_durable';
    await publishCredit(AMQP_URL, q, credit('pd-1', 'pd_acc', 1));
    const conn = await amqp.connect(AMQP_URL);
    try {
      const ch = await conn.createChannel();
      ch.on('error', () => undefined);
      await expect(ch.assertQueue(q, { durable: false })).rejects.toBeInstanceOf(Error);
    } finally {
      await conn.close();
    }
  });
});

describe('LedgerConsumer', () => {
  it('init tabloları oluşturur ve bilinmeyen hesabın bakiyesi 0 döner', async () => {
    const c = new LedgerConsumer(DATABASE_URL, AMQP_URL, 'r8_init_new');
    try {
      await c.init();
      expect(await c.balance('init_unknown_acc')).toBe(0);
    } finally {
      await c.close();
    }
  });

  it('init tekrar çağrılınca mevcut bakiyeleri silmez', async () => {
    const q = 'r8_init_again';
    const a = await startConsumer(q);
    const b = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    try {
      await publishCredit(AMQP_URL, q, credit('ia-1', 'ia_acc', 5));
      await waitUntil(async () => (await a.balance('ia_acc')) === 5);
      await b.init();
      expect(await b.balance('ia_acc')).toBe(5);
    } finally {
      await b.close();
      await a.close();
    }
  });

  it('start, başlamadan önce kuyruğa girmiş geçerli mesajları bakiyeye işler', async () => {
    const q = 'r8_start_prequeued';
    await publishCredit(AMQP_URL, q, credit('sp-1', 'sp_acc', 9));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('sp_acc')) === 9);
      expect(await c.balance('sp_acc')).toBe(9);
    } finally {
      await c.close();
    }
  });

  it('her geçerli mesaj amount kadar hesabın bakiyesine ekler', async () => {
    const q = 'r8_add_amounts';
    await publishCredit(AMQP_URL, q, credit('aa-1', 'aa_acc', 5));
    await publishCredit(AMQP_URL, q, credit('aa-2', 'aa_acc', 7));
    await publishCredit(AMQP_URL, q, credit('aa-3', 'aa_other', 3));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('aa_other')) === 3);
      expect(await c.balance('aa_acc')).toBe(12);
      expect(await c.balance('aa_other')).toBe(3);
    } finally {
      await c.close();
    }
  });

  it('amount 1 (en küçük pozitif tam sayı) kabul edilir ve bakiyeye eklenir', async () => {
    const q = 'r8_amount_one';
    await publishCredit(AMQP_URL, q, credit('one-1', 'one_acc', 1));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('one_acc')) === 1);
      expect(await c.balance('one_acc')).toBe(1);
    } finally {
      await c.close();
    }
  });

  it('boş messageId ve boş account metin olarak geçerlidir ve işlenir', async () => {
    const q = 'r8_empty_text';
    await publishCredit(AMQP_URL, q, credit('', '', 2));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('')) === 2);
      expect(await c.balance('')).toBe(2);
    } finally {
      await c.close();
    }
  });

  it('aynı messageId ile gelen ikinci mesaj gövdesi farklı olsa da bakiyeye etki etmez', async () => {
    const q = 'r8_dedup_body';
    await publishCredit(AMQP_URL, q, credit('dup-1', 'dup_acc', 10));
    await publishCredit(AMQP_URL, q, credit('dup-1', 'dup_acc', 99));
    await publishCredit(AMQP_URL, q, credit('dup-marker', 'dup_mark', 1));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('dup_mark')) === 1);
      expect(await c.balance('dup_acc')).toBe(10);
    } finally {
      await c.close();
    }
  });

  it('iki tüketici aynı kuyruğu dinlerken her mesaj iki kez gelse de her messageId bir kez işlenir', async () => {
    const q = 'r8_two_consumers';
    const msgs = [1, 2, 3, 4, 5, 6].map((i) => credit(`tc-${i}`, 'tc_acc', i));
    for (const m of msgs) {
      await publishCredit(AMQP_URL, q, m);
      await publishCredit(AMQP_URL, q, m);
    }
    const a = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    const b = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    try {
      await a.init();
      await b.init();
      await a.start();
      await b.start();
      await waitUntil(async () => (await a.balance('tc_acc')) === 21);
      await sleep(1000);
      expect(await a.balance('tc_acc')).toBe(21);
      expect(await b.balance('tc_acc')).toBe(21);
    } finally {
      await a.close();
      await b.close();
    }
  });

  it('stop dinlemeyi durdurur; sonra gelen mesaj işlenmez ve kuyrukta kalır', async () => {
    const q = 'r8_stop';
    const c = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    const d = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    try {
      await c.init();
      await c.start();
      await c.stop();
      await publishCredit(AMQP_URL, q, credit('stop-1', 'stop_acc', 4));
      await sleep(1000);
      expect(await c.balance('stop_acc')).toBe(0);
      await d.init();
      await d.start();
      await waitUntil(async () => (await d.balance('stop_acc')) === 4);
      expect(await d.balance('stop_acc')).toBe(4);
    } finally {
      await d.close();
      await c.close();
    }
  });

  it('close dinlemeyi durdurur ve bağlantıları kapatır; sonra gelen mesaj işlenmez', async () => {
    const q = 'r8_close';
    const c = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    const d = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    try {
      await c.init();
      await c.start();
      await c.close();
      await publishCredit(AMQP_URL, q, credit('close-1', 'close_acc', 3));
      await sleep(1000);
      await d.init();
      await d.start();
      await waitUntil(async () => (await d.balance('close_acc')) === 3);
      expect(await d.balance('close_acc')).toBe(3);
    } finally {
      await d.close();
    }
  });

  it('bozuk JSON mesajı atılır ve arkasındaki geçerli mesaj işlenir', async () => {
    const q = 'r8_bad_json';
    await rawSend(q, ['{bozuk json']);
    await publishCredit(AMQP_URL, q, credit('bj-ok', 'bj_acc', 6));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('bj_acc')) === 6);
      expect(await c.balance('bj_acc')).toBe(6);
    } finally {
      await c.close();
    }
  });

  it('messageId metin olmayan mesajlar atılır ve arkasındaki geçerli mesaj işlenir', async () => {
    const q = 'r8_bad_msgid';
    await rawSend(q, [
      JSON.stringify({ messageId: 42, account: 'bmi_num', amount: 3 }),
      JSON.stringify({ messageId: null, account: 'bmi_null', amount: 3 }),
    ]);
    await publishCredit(AMQP_URL, q, credit('bmi-ok', 'bmi_ok', 8));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('bmi_ok')) === 8);
      expect(await c.balance('bmi_num')).toBe(0);
      expect(await c.balance('bmi_null')).toBe(0);
    } finally {
      await c.close();
    }
  });

  it('account metin olmayan (veya eksik) mesajlar atılır ve arkasındaki geçerli mesaj işlenir', async () => {
    const q = 'r8_bad_account';
    await rawSend(q, [
      JSON.stringify({ messageId: 'ba-num', account: 7, amount: 3 }),
      JSON.stringify({ messageId: 'ba-missing', amount: 3 }),
    ]);
    await publishCredit(AMQP_URL, q, credit('ba-ok2', 'ba_ok2', 8));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('ba_ok2')) === 8);
      expect(await c.balance('7')).toBe(0);
      expect(await c.balance('ba_missing')).toBe(0);
    } finally {
      await c.close();
    }
  });

  it('amount pozitif tam sayı olmayan (0, negatif, 1.5, metin, eksik) mesajlar atılır ve arkasındaki geçerli mesaj işlenir', async () => {
    const q = 'r8_bad_amount';
    const bad: (number | string)[] = [0, -5, 1.5, '10'];
    const bodies = bad.map((amount, i) => JSON.stringify({ messageId: `ba-${i}`, account: `ba_acc_${i}`, amount }));
    bodies.push(JSON.stringify({ messageId: 'ba-missing-amount', account: 'ba_acc_missing' }));
    await rawSend(q, bodies);
    await publishCredit(AMQP_URL, q, credit('ba-ok', 'ba_ok', 2));
    const c = await startConsumer(q);
    try {
      await waitUntil(async () => (await c.balance('ba_ok')) === 2);
      for (let i = 0; i < bad.length; i++) {
        expect(await c.balance(`ba_acc_${i}`)).toBe(0);
      }
      expect(await c.balance('ba_acc_missing')).toBe(0);
    } finally {
      await c.close();
    }
  });

  it('veritabanı hatasında geçerli mesaj atılmaz, kuyruğa geri konur ve tablolar düzelince işlenir', async () => {
    const q = 'r8_requeue';
    const c = new LedgerConsumer(DATABASE_URL, AMQP_URL, q);
    try {
      await withDb(async (db) => {
        const r = await db.query(`SELECT tablename FROM pg_tables WHERE schemaname = 'public'`);
        for (const row of r.rows) {
          await db.query(`DROP TABLE IF EXISTS "${row.tablename}" CASCADE`);
        }
      });
      await c.init();
      await withDb(async (db) => {
        const r = await db.query(`SELECT tablename FROM pg_tables WHERE schemaname = 'public' AND right(tablename, 6) <> '_gizli'`);
        for (const row of r.rows) {
          const t: string = row.tablename;
          await db.query(`ALTER TABLE "${t}" RENAME TO "${t}_gizli"`);
        }
      });
      await c.start();
      await publishCredit(AMQP_URL, q, credit('rq-1', 'rq_acc', 7));
      await sleep(1500);
      await restoreHidden();
      await waitUntil(async () => (await c.balance('rq_acc')) === 7);
      await sleep(500);
      expect(await c.balance('rq_acc')).toBe(7);
    } finally {
      await c.close();
      await restoreHidden();
    }
  });
});
