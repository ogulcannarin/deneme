import { describe, it, expect } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { Credit, publishCredit, LedgerConsumer } from './r8_ledger_consumer';

const DB = DATABASE_URL;
const AMQP = AMQP_URL;

function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

async function waitFor(check: () => Promise<boolean>): Promise<void> {
  for (let i = 0; i < 200; i++) {
    if (await check()) return;
    await sleep(50);
  }
}

async function waitBalance(c: LedgerConsumer, account: string, expected: number): Promise<void> {
  await waitFor(async () => (await c.balance(account)) === expected);
}

// Publishes raw message bodies (strings) to a durable queue over one connection.
async function rawPublish(queue: string, bodies: string[]): Promise<void> {
  const conn = await amqp.connect(AMQP);
  try {
    const ch = await conn.createChannel();
    await ch.assertQueue(queue, { durable: true });
    for (const body of bodies) {
      ch.sendToQueue(queue, Buffer.from(body, 'utf8'));
    }
    await ch.close();
  } finally {
    await conn.close();
  }
}

// Creates a consumer on the queue, runs the body, and always closes the consumer.
async function run<T>(queue: string, body: (c: LedgerConsumer) => Promise<T>): Promise<T> {
  const c = new LedgerConsumer(DB, AMQP, queue);
  try {
    await c.init();
    await c.start();
    return await body(c);
  } finally {
    await c.close();
  }
}

describe('kuyruk tüketimi ve bakiye', () => {
  it('başlatılan tüketici kuyruğa gelen geçerli mesajı işler ve hesap bakiyesine ekler', async () => {
    await run('r8-t-basic', async (c) => {
      await publishCredit(AMQP, 'r8-t-basic', { messageId: 'b1', account: 'acc-basic', amount: 5 });
      await waitBalance(c, 'acc-basic', 5);
      expect(await c.balance('acc-basic')).toBe(5);
    });
  });

  it('birden fazla farklı messageId için her mesajın amount değeri hesap bakiyesine toplanır', async () => {
    await run('r8-t-sum', async (c) => {
      await publishCredit(AMQP, 'r8-t-sum', { messageId: 's1', account: 'acc-sum', amount: 3 });
      await publishCredit(AMQP, 'r8-t-sum', { messageId: 's2', account: 'acc-sum', amount: 4 });
      await waitBalance(c, 'acc-sum', 7);
      expect(await c.balance('acc-sum')).toBe(7);
    });
  });

  it('amount tam olarak 1 olan geçerli mesaj bakiyeyi 1 artırır', async () => {
    await run('r8-t-one', async (c) => {
      await publishCredit(AMQP, 'r8-t-one', { messageId: 'one1', account: 'acc-one', amount: 1 });
      await waitBalance(c, 'acc-one', 1);
      expect(await c.balance('acc-one')).toBe(1);
    });
  });

  it('balance bilinmeyen bir hesap için 0 döndürür', async () => {
    await run('r8-t-unknown', async (c) => {
      expect(await c.balance('acc-hic-yok')).toBe(0);
    });
  });

  it('bakiye PostgreSQL veritabanında saklanır: aynı URL ile yeni bir tüketici aynı bakiyeyi görür', async () => {
    await run('r8-t-persist', async (c) => {
      await publishCredit(AMQP, 'r8-t-persist', { messageId: 'p1', account: 'acc-persist', amount: 6 });
      await waitBalance(c, 'acc-persist', 6);
    });
    const other = new LedgerConsumer(DB, AMQP, 'r8-t-persist-other');
    try {
      await other.init();
      expect(await other.balance('acc-persist')).toBe(6);
    } finally {
      await other.close();
    }
  });

  it('init tabloları oluşturur: init sonrası bilinmeyen hesabın bakiyesi 0 döner ve init iki kez çağrılabilir', async () => {
    const c = new LedgerConsumer(DB, AMQP, 'r8-t-init');
    try {
      await c.init();
      await c.init();
      expect(await c.balance('acc-init-yok')).toBe(0);
    } finally {
      await c.close();
    }
  });
});

describe('tekrar eden mesajlar', () => {
  it('aynı messageId ile gelen ikinci mesaj gövdesi farklı olsa bile bakiyeyi değiştirmez', async () => {
    await run('r8-t-dup-body', async (c) => {
      await publishCredit(AMQP, 'r8-t-dup-body', { messageId: 'dup-a', account: 'acc-dup-body', amount: 5 });
      await publishCredit(AMQP, 'r8-t-dup-body', { messageId: 'dup-a', account: 'acc-dup-body', amount: 100 });
      await publishCredit(AMQP, 'r8-t-dup-body', { messageId: 'dup-sentinel', account: 'acc-dup-sentinel', amount: 1 });
      await waitBalance(c, 'acc-dup-sentinel', 1);
      expect(await c.balance('acc-dup-body')).toBe(5);
    });
  });

  it('aynı mesajın birebir tekrar gelmesi bakiyeyi ikinci kez artırmaz', async () => {
    await run('r8-t-dup-same', async (c) => {
      const msg = { messageId: 'same-1', account: 'acc-dup-same', amount: 5 };
      await publishCredit(AMQP, 'r8-t-dup-same', msg);
      await publishCredit(AMQP, 'r8-t-dup-same', msg);
      await publishCredit(AMQP, 'r8-t-dup-same', { messageId: 'same-sentinel', account: 'acc-same-sentinel', amount: 1 });
      await waitBalance(c, 'acc-same-sentinel', 1);
      expect(await c.balance('acc-dup-same')).toBe(5);
    });
  });

  it('aynı kuyruğu iki tüketici dinlerken her mesaj iki kez gelse bile her messageId tam bir kez işlenir', async () => {
    const q = 'r8-t-two-consumers';
    const c1 = new LedgerConsumer(DB, AMQP, q);
    const c2 = new LedgerConsumer(DB, AMQP, q);
    try {
      await c1.init();
      await c2.init();
      await c1.start();
      await c2.start();
      const bodies: string[] = [];
      for (let i = 0; i < 20; i++) {
        const body = JSON.stringify({ messageId: `e1-${i}`, account: 'acc-two', amount: 1 });
        bodies.push(body, body);
      }
      await rawPublish(q, bodies);
      await waitBalance(c1, 'acc-two', 20);
      await sleep(500);
      expect(await c1.balance('acc-two')).toBe(20);
    } finally {
      await c1.close();
      await c2.close();
    }
  });
});

describe('bozuk mesajlar', () => {
  it('JSON olmayan mesaj etki yapmadan atılır ve arkasındaki geçerli mesaj işlenir', async () => {
    await run('r8-t-nonjson', async (c) => {
      await rawPublish('r8-t-nonjson', ['{bozuk json', 'bu json degil']);
      await publishCredit(AMQP, 'r8-t-nonjson', { messageId: 'k-ok', account: 'acc-nonjson', amount: 3 });
      await waitBalance(c, 'acc-nonjson', 3);
      expect(await c.balance('acc-nonjson')).toBe(3);
    });
  });

  it('messageId ya da account metin olmayan mesaj etki yapmadan atılır', async () => {
    await run('r8-t-types', async (c) => {
      await publishCredit(AMQP, 'r8-t-types', { messageId: 7, account: 'acc-num-id', amount: 5 } as unknown as Credit);
      await publishCredit(AMQP, 'r8-t-types', { messageId: 'bad-acc', account: 12, amount: 5 } as unknown as Credit);
      await publishCredit(AMQP, 'r8-t-types', { messageId: null, account: 'acc-null-id', amount: 5 } as unknown as Credit);
      await publishCredit(AMQP, 'r8-t-types', { messageId: 'types-sentinel', account: 'acc-types-ok', amount: 2 });
      await waitBalance(c, 'acc-types-ok', 2);
      expect(await c.balance('acc-num-id')).toBe(0);
      expect(await c.balance('12')).toBe(0);
      expect(await c.balance('acc-null-id')).toBe(0);
    });
  });

  it('amount pozitif tam sayı olmayan mesajlar (0, negatif, 1.5, metin, null) etki yapmadan atılır ve sonraki mesaj işlenir', async () => {
    await run('r8-t-amount', async (c) => {
      const bad: unknown[] = [0, -3, 1.5, '5', null];
      const bodies = bad.map((amount, i) => JSON.stringify({ messageId: `amt-${i}`, account: `acc-amt-${i}`, amount }));
      await rawPublish('r8-t-amount', bodies);
      await publishCredit(AMQP, 'r8-t-amount', { messageId: 'amt-ok', account: 'acc-amt-ok', amount: 1 });
      await waitBalance(c, 'acc-amt-ok', 1);
      for (let i = 0; i < bad.length; i++) {
        expect(await c.balance(`acc-amt-${i}`)).toBe(0);
      }
    });
  });

  it('boş metin messageId ve boş metin account geçerli sayılır ve bakiyeye eklenir', async () => {
    await run('r8-t-empty', async (c) => {
      await publishCredit(AMQP, 'r8-t-empty', { messageId: '', account: 'acc-emptyid', amount: 2 });
      await publishCredit(AMQP, 'r8-t-empty', { messageId: 'e-acc', account: '', amount: 3 });
      await waitBalance(c, 'acc-emptyid', 2);
      await waitBalance(c, '', 3);
      expect(await c.balance('acc-emptyid')).toBe(2);
      expect(await c.balance('')).toBe(3);
    });
  });
});

describe('publishCredit, start, stop ve close', () => {
  it('publishCredit kuyruğu kalıcı (durable) olarak oluşturur', async () => {
    const q = 'r8-t-durable';
    await publishCredit(AMQP, q, { messageId: 'd1', account: 'acc-durable', amount: 1 });
    const conn = await amqp.connect(AMQP);
    try {
      const ch = await conn.createChannel();
      await expect(ch.assertQueue(q, { durable: false })).rejects.toThrow(Error);
    } finally {
      await conn.close();
    }
  });

  it('publishCredit mesajı JSON olarak kuyruğa gönderir', async () => {
    const q = 'r8-t-json';
    await publishCredit(AMQP, q, { messageId: 'j1', account: 'acc-json', amount: 9 });
    const conn = await amqp.connect(AMQP);
    try {
      const ch = await conn.createChannel();
      await ch.assertQueue(q, { durable: true });
      const got = await ch.get(q, { noAck: true });
      if (got === false) throw new Error('kuyrukta mesaj yok');
      expect(JSON.parse(got.content.toString('utf8'))).toEqual({ messageId: 'j1', account: 'acc-json', amount: 9 });
    } finally {
      await conn.close();
    }
  });

  it('stop çağrıldıktan sonra kuyruğa gelen mesaj işlenmez ve bakiye 0 kalır', async () => {
    const q = 'r8-t-stop';
    const c = new LedgerConsumer(DB, AMQP, q);
    try {
      await c.init();
      await c.start();
      await c.stop();
      await publishCredit(AMQP, q, { messageId: 's1', account: 'acc-stop', amount: 4 });
      await sleep(800);
      expect(await c.balance('acc-stop')).toBe(0);
    } finally {
      await c.close();
    }
  });

  it('close dinlemeyi durdurur ve bütün bağlantıları kapatır; close sonucu tanımsızdır', async () => {
    const c = new LedgerConsumer(DB, AMQP, 'r8-t-close');
    await c.init();
    await c.start();
    await expect(c.close()).resolves.toBeUndefined();
  });
});
