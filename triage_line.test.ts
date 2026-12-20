import { describe, it, expect, afterEach } from 'vitest';
import amqp from 'amqplib';
import { TriageLine, Ticket, Taken } from './triage_line';
import { AMQP_URL } from './sandbox_services';

let counter = 0;
function clinic(): string {
  counter += 1;
  return `clinic${counter}`;
}

const opened: TriageLine[] = [];

async function openLine(c: string): Promise<TriageLine> {
  const line = new TriageLine(AMQP_URL, c);
  opened.push(line);
  await line.init();
  return line;
}

afterEach(async () => {
  for (const line of opened.splice(0)) {
    try {
      await line.close();
    } catch {
      // already closed by the test
    }
  }
});

function ticket(id: string, urgency: number, note: string): Ticket {
  return { id, urgency, note };
}

async function takeOne(line: TriageLine): Promise<Taken> {
  const t = await line.next();
  if (t === null) {
    throw new Error('expected a waiting patient');
  }
  return t;
}

async function rawOpen() {
  const conn = await amqp.connect(AMQP_URL);
  const ch = await conn.createChannel();
  return { conn, ch };
}

async function rawClose(r: { conn: { close(): Promise<void> }; ch: { close(): Promise<void> } }): Promise<void> {
  try {
    await r.ch.close();
  } catch {
    // channel already closed
  }
  await r.conn.close();
}

interface Peeked {
  text: string;
  priority: number | undefined;
  deliveryMode: number | undefined;
  redelivered: boolean;
}

async function peekAll(queue: string): Promise<Peeked[]> {
  const r = await rawOpen();
  const out: Peeked[] = [];
  try {
    for (;;) {
      const m = await r.ch.get(queue, { noAck: true });
      if (m === false) {
        break;
      }
      out.push({
        text: m.content.toString('utf8'),
        priority: m.properties.priority,
        deliveryMode: m.properties.deliveryMode,
        redelivered: m.fields.redelivered,
      });
    }
  } finally {
    await rawClose(r);
  }
  return out;
}

async function texts(queue: string): Promise<string[]> {
  const msgs = await peekAll(queue);
  return msgs.map((m) => m.text);
}

async function readyCount(queue: string): Promise<number> {
  const r = await rawOpen();
  try {
    const ok = await r.ch.checkQueue(queue);
    return ok.messageCount;
  } finally {
    await rawClose(r);
  }
}

async function publishRaw(queue: string, text: string, priority: number): Promise<void> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createConfirmChannel();
    ch.sendToQueue(queue, Buffer.from(text, 'utf8'), { priority });
    await ch.waitForConfirms();
    await ch.close();
  } finally {
    await conn.close();
  }
}

async function declarationAccepted(
  queue: string,
  options: { durable: boolean; arguments?: Record<string, number> },
): Promise<boolean> {
  const conn = await amqp.connect(AMQP_URL);
  let refused = false;
  try {
    const ch = await conn.createChannel();
    ch.on('error', () => {
      refused = true;
    });
    try {
      await ch.assertQueue(queue, options);
    } catch {
      refused = true;
    }
    if (!refused) {
      try {
        await ch.close();
      } catch {
        // ignore
      }
    }
  } finally {
    await conn.close();
  }
  return !refused;
}

describe('kuyruk kurulumu', () => {
  it('init, triage.<clinic> kuyruğunu kalıcı ve tek argümanı x-max-priority: 5 ile kurar; farklı bir tanım reddedilir', async () => {
    const c = clinic();
    await openLine(c);
    const q = `triage.${c}`;
    expect(await declarationAccepted(q, { durable: true, arguments: { 'x-max-priority': 10 } })).toBe(false);
    expect(await declarationAccepted(q, { durable: false, arguments: { 'x-max-priority': 5 } })).toBe(false);
    expect(await declarationAccepted(q, { durable: true, arguments: { 'x-max-priority': 5 } })).toBe(true);
  });

  it('init, triage.<clinic>.broken kuyruğunu argümansız kalıcı olarak kurar', async () => {
    const c = clinic();
    await openLine(c);
    const q = `triage.${c}.broken`;
    expect(await declarationAccepted(q, { durable: true, arguments: { 'x-max-priority': 5 } })).toBe(false);
    expect(await declarationAccepted(q, { durable: true })).toBe(true);
  });

  it('farklı kliniklerin sıraları birbirinden bağımsızdır', async () => {
    const ca = clinic();
    const cb = clinic();
    const a = await openLine(ca);
    const b = await openLine(cb);
    await a.register(ticket('p1', 3, 'n'));
    expect(await a.waiting()).toBe(1);
    expect(await b.waiting()).toBe(0);
    expect(await b.next()).toBeNull();
  });
});

describe('kayıt', () => {
  it('urgency 0 ya da 6 olan kayıt RangeError fırlatır ve sıraya eklenmez', async () => {
    const line = await openLine(clinic());
    await expect(line.register(ticket('p', 0, 'n'))).rejects.toThrow(RangeError);
    await expect(line.register(ticket('p', 6, 'n'))).rejects.toThrow(RangeError);
    expect(await line.waiting()).toBe(0);
  });

  it('urgency tam sayı olmayan (2.5 ya da NaN) kayıt RangeError fırlatır ve sıraya eklenmez', async () => {
    const line = await openLine(clinic());
    await expect(line.register(ticket('p', 2.5, 'n'))).rejects.toThrow(RangeError);
    await expect(line.register(ticket('p', Number.NaN, 'n'))).rejects.toThrow(RangeError);
    expect(await line.waiting()).toBe(0);
  });

  it('urgency 1 ve 5 sınır değerleri kabul edilir', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('low', 1, 'n'));
    await line.register(ticket('high', 5, 'n'));
    expect(await line.waiting()).toBe(2);
  });

  it('boş id ile kayıt RangeError fırlatır ve sıraya eklenmez', async () => {
    const line = await openLine(clinic());
    await expect(line.register(ticket('', 3, 'n'))).rejects.toThrow(RangeError);
    expect(await line.waiting()).toBe(0);
  });

  it('register, mesaj broker tarafından onaylandıktan sonra tamamlanır: dönüşten hemen sonra kuyruk derinliği artmış olur', async () => {
    const c = clinic();
    const line = await openLine(c);
    const q = `triage.${c}`;
    for (let i = 1; i <= 5; i++) {
      await line.register(ticket(`p${i}`, 2, 'n'));
      expect(await readyCount(q)).toBe(i);
    }
  });

  it('register kalıcı mesaj yayınlar; içerik {"id","urgency","note"} JSON nesnesi ve mesaj önceliği urgency değeridir', async () => {
    const c = clinic();
    const line = await openLine(c);
    await line.register(ticket('p9', 4, 'fever'));
    const msgs = await peekAll(`triage.${c}`);
    expect(msgs.length).toBe(1);
    const m = msgs[0] as Peeked;
    expect(JSON.parse(m.text)).toEqual({ id: 'p9', urgency: 4, note: 'fever' });
    expect(m.priority).toBe(4);
    expect(m.deliveryMode).toBe(2);
  });
});

describe('alma ve bitirme', () => {
  it('next, en acil bekleyen hastayı önce verir', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('a', 2, 'na'));
    await line.register(ticket('b', 5, 'nb'));
    await line.register(ticket('c', 1, 'nc'));
    const first = await takeOne(line);
    expect(first.id).toBe('b');
    expect(first.urgency).toBe(5);
    expect(first.note).toBe('nb');
    expect((await takeOne(line)).id).toBe('a');
    expect((await takeOne(line)).id).toBe('c');
  });

  it('next, aynı aciliyetteki hastaları geliş sırasıyla verir', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('x', 3, 'n'));
    await line.register(ticket('y', 3, 'n'));
    await line.register(ticket('z', 3, 'n'));
    expect((await takeOne(line)).id).toBe('x');
    expect((await takeOne(line)).id).toBe('y');
    expect((await takeOne(line)).id).toBe('z');
  });

  it('sıra boşken next null döndürür', async () => {
    const line = await openLine(clinic());
    expect(await line.next()).toBeNull();
  });

  it('next ile alınan hasta bitirilene ya da geri konana kadar başka alıcıya verilmez', async () => {
    const c = clinic();
    const l1 = await openLine(c);
    const l2 = await openLine(c);
    await l1.register(ticket('a', 3, 'n'));
    await l1.register(ticket('b', 3, 'n'));
    const ta: Taken | null = await l1.next();
    const tb = await l2.next();
    expect(ta?.id).toBe('a');
    expect(tb?.id).toBe('b');
    expect(await l2.next()).toBeNull();
  });

  it('done hastayı sıradan kalıcı olarak düşürür', async () => {
    const c = clinic();
    const l1 = await openLine(c);
    const l2 = await openLine(c);
    await l1.register(ticket('a', 2, 'n'));
    const t = await takeOne(l1);
    await t.done();
    expect(await l1.waiting()).toBe(0);
    expect(await l2.next()).toBeNull();
  });

  it('putBack hastayı eski yerine koyar; aynı aciliyetteki hastalardan önce tekrar verilir ve returned true olur', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('a', 3, 'n'));
    await line.register(ticket('b', 3, 'n'));
    const t1 = await takeOne(line);
    expect(t1.id).toBe('a');
    await t1.putBack();
    const t2 = await takeOne(line);
    expect(t2.id).toBe('a');
    expect(t2.returned).toBe(true);
  });

  it('putBack, aradaki başkaları alınmış olsa bile hastayı aynı aciliyetteki sonradan gelenlerden önce geri koyar', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('a', 3, 'n'));
    await line.register(ticket('b', 3, 'n'));
    await line.register(ticket('c', 3, 'n'));
    const ta = await takeOne(line);
    const tb = await takeOne(line);
    expect(ta.id).toBe('a');
    expect(tb.id).toBe('b');
    await ta.putBack();
    expect((await takeOne(line)).id).toBe('a');
  });

  it('done çağrıldıktan sonra aynı Taken üzerinde putBack Error fırlatır', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('a', 2, 'n'));
    const t = await takeOne(line);
    await t.done();
    await expect(t.putBack()).rejects.toThrow(Error);
  });

  it('putBack çağrıldıktan sonra aynı Taken üzerinde yeniden putBack Error fırlatır', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('a', 2, 'n'));
    const t = await takeOne(line);
    await t.putBack();
    await expect(t.putBack()).rejects.toThrow(Error);
  });

  it('next ile ilk kez alınan hastanın returned değeri false', async () => {
    const line = await openLine(clinic());
    await line.register(ticket('a', 2, 'n'));
    const t = await takeOne(line);
    expect(t.returned).toBe(false);
  });

  it('close, bitirilmemiş alınmış hastaları sıraya geri döndürür; geri dönen hasta returned true olur', async () => {
    const c = clinic();
    const l1 = await openLine(c);
    await l1.register(ticket('a', 2, 'n'));
    const held = await takeOne(l1);
    expect(held.id).toBe('a');
    await l1.close();
    const l2 = await openLine(c);
    const back = await takeOne(l2);
    expect(back.id).toBe('a');
    expect(back.returned).toBe(true);
  });

  it('close, bitirilmiş (done) hastaları sıraya geri döndürmez', async () => {
    const c = clinic();
    const l1 = await openLine(c);
    await l1.register(ticket('a', 2, 'n'));
    await l1.register(ticket('b', 2, 'n'));
    const ta = await takeOne(l1);
    expect(ta.id).toBe('a');
    await ta.done();
    await l1.close();
    const l2 = await openLine(c);
    expect((await takeOne(l2)).id).toBe('b');
    expect(await l2.next()).toBeNull();
  });
});

describe('bekleyenler ve bozuk mesajlar', () => {
  it('waiting, alınmamış bekleyen geçerli hasta sayısını döndürür', async () => {
    const line = await openLine(clinic());
    expect(await line.waiting()).toBe(0);
    await line.register(ticket('a', 1, 'n'));
    await line.register(ticket('b', 2, 'n'));
    await line.register(ticket('c', 3, 'n'));
    expect(await line.waiting()).toBe(3);
    await takeOne(line);
    expect(await line.waiting()).toBe(2);
  });

  it('waiting, geçersiz (kuyrukta duran yabancı) mesajları saymaz', async () => {
    const c = clinic();
    const line = await openLine(c);
    const q = `triage.${c}`;
    await publishRaw(q, 'not json', 0);
    await publishRaw(q, '{"id":"","urgency":3,"note":"x"}', 0);
    await line.register(ticket('a', 3, 'n'));
    expect(await line.waiting()).toBe(1);
  });

  it('JSON olmayan mesaj içeriği değişmeden triage.<clinic>.broken kuyruğuna taşınır ve next geçerli hastayla devam eder', async () => {
    const c = clinic();
    const line = await openLine(c);
    await publishRaw(`triage.${c}`, 'not json {', 5);
    await line.register(ticket('a', 1, 'n'));
    const t = await takeOne(line);
    expect(t.id).toBe('a');
    expect(await texts(`triage.${c}.broken`)).toEqual(['not json {']);
  });

  it('id ya da urgency kurallarını bozan mesajlar içerikleri değişmeden broken kuyruğuna taşınır ve next geçerli hastayı verir', async () => {
    const c = clinic();
    const line = await openLine(c);
    const bad = [
      '{"id":"","urgency":3,"note":"x"}',
      '{"id":"x","urgency":6,"note":"x"}',
      '{"id":"x","urgency":0,"note":"x"}',
      '{"id":"x","urgency":2.5,"note":"x"}',
      '{"urgency":2,"note":"x"}',
      '{"id":"x","urgency":"3","note":"x"}',
    ];
    for (const text of bad) {
      await publishRaw(`triage.${c}`, text, 5);
    }
    await line.register(ticket('a', 1, 'n'));
    const t = await takeOne(line);
    expect(t.id).toBe('a');
    expect(await texts(`triage.${c}.broken`)).toEqual(bad);
  });

  it('yalnızca geçersiz mesaj kalan sırada next null döndürür ve mesaj broken kuyruğuna taşınır', async () => {
    const c = clinic();
    const line = await openLine(c);
    await publishRaw(`triage.${c}`, 'garbage', 0);
    expect(await line.next()).toBeNull();
    expect(await texts(`triage.${c}.broken`)).toEqual(['garbage']);
    expect(await line.waiting()).toBe(0);
  });

  it('aynı kliniği kullanan iki TriageLine aynı sırayı görür', async () => {
    const c = clinic();
    const l1 = await openLine(c);
    const l2 = await openLine(c);
    await l1.register(ticket('a', 2, 'n'));
    await l1.register(ticket('b', 4, 'n'));
    expect((await takeOne(l2)).id).toBe('b');
    expect((await takeOne(l1)).id).toBe('a');
  });
});
