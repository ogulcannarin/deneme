import amqp from 'amqplib';
import { describe, it, expect } from 'vitest';
import { AMQP_URL } from './sandbox_services';
import { publish, RetryingConsumer } from './r8_retry_consumer';

let seq = 0;
function qname(tag: string): string {
  seq += 1;
  return 'r8_' + seq + '_' + tag;
}

const sleep = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

async function waitFor(cond: () => boolean): Promise<void> {
  for (let i = 0; i < 200; i++) {
    if (cond()) return;
    await sleep(50);
  }
  throw new Error('timeout waiting for condition');
}

async function createQueue(q: string): Promise<void> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    await ch.assertQueue(q, { durable: true });
  } finally {
    await conn.close();
  }
}

async function drain(q: string): Promise<any[]> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    await ch.assertQueue(q, { durable: true });
    const out: any[] = [];
    for (;;) {
      const m: any = await ch.get(q, { noAck: true });
      if (!m) break;
      out.push(m);
    }
    return out;
  } finally {
    await conn.close();
  }
}

async function bodiesOf(q: string): Promise<string[]> {
  const msgs = await drain(q);
  return msgs.map((m: any) => m.content.toString());
}

async function failedCount(q: string): Promise<number> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    const r: any = await ch.checkQueue(q);
    return r.messageCount;
  } finally {
    await conn.close();
  }
}

async function notDurableCode(q: string): Promise<number> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    try {
      await ch.assertQueue(q, { durable: false });
      return 0;
    } catch (e: any) {
      return e.code;
    }
  } finally {
    await conn.close();
  }
}

async function withConsumer(
  q: string,
  max: number,
  handler: (body: string) => Promise<void>,
  body: (c: RetryingConsumer) => Promise<void>
): Promise<void> {
  const c = new RetryingConsumer(AMQP_URL, q, max);
  await c.start(handler);
  try {
    await body(c);
  } finally {
    await c.stop();
  }
}

it('publish, gövdesi kalıcı (persistent) bir mesaj olarak kuyruğa gönderir', async () => {
  const q = qname('pub');
  await createQueue(q);
  await publish(AMQP_URL, q, 'merhaba');
  const msgs = await drain(q);
  expect(msgs.length).toBe(1);
  expect(msgs[0].content.toString()).toBe('merhaba');
  expect(msgs[0].properties.deliveryMode).toBe(2);
});

it('publish, mesaj gövdesini hiç değiştirmeden gönderir', async () => {
  const q = qname('pubbody');
  await createQueue(q);
  const text = 'satır 1 / satır 2 ü';
  await publish(AMQP_URL, q, text);
  expect(await bodiesOf(q)).toEqual([text]);
});

it('start, kuyruğu kalıcı (durable) olarak oluşturur', async () => {
  const q = qname('durq');
  const seen: string[] = [];
  await withConsumer(q, 3, async (b) => { seen.push(b); }, async () => {
    expect(await notDurableCode(q)).toBe(406);
    await publish(AMQP_URL, q, 'd');
    await waitFor(() => seen.length >= 1);
    expect(seen).toEqual(['d']);
  });
});

it('start, `${queue}.failed` kuyruğunu kalıcı (durable) olarak oluşturur', async () => {
  const q = qname('durf');
  const f = q + '.failed';
  await withConsumer(q, 1, async () => { throw new Error('boom'); }, async () => {
    expect(await notDurableCode(f)).toBe(406);
    await publish(AMQP_URL, q, 'f');
    for (let i = 0; i < 200; i++) {
      if ((await failedCount(f)) >= 1) break;
      await sleep(50);
    }
    expect(await bodiesOf(f)).toEqual(['f']);
  });
});

it('start, kuyruk boşken hemen çözülür ve sonradan gelen mesajı işler', async () => {
  const q = qname('late');
  const seen: string[] = [];
  await withConsumer(q, 3, async (b) => { seen.push(b); }, async () => {
    await publish(AMQP_URL, q, 'late');
    await waitFor(() => seen.length >= 1);
    expect(seen).toEqual(['late']);
  });
});

it('handler ilk denemede başarılı olursa mesaj bir kez işlenir ve .failed kuyruğuna gitmez', async () => {
  const q = qname('ok');
  const seen: string[] = [];
  await withConsumer(q, 3, async (b) => { seen.push(b); }, async () => {
    await publish(AMQP_URL, q, 'm1');
    await waitFor(() => seen.length >= 1);
    await sleep(300);
    expect(seen).toEqual(['m1']);
    expect(await failedCount(q + '.failed')).toBe(0);
  });
});

it('ilk denemede hata veren, ikincide başarılı olan mesaj .failed kuyruğuna gitmez', async () => {
  const q = qname('retry2');
  const seen: string[] = [];
  await withConsumer(q, 3, async (b) => {
    seen.push(b);
    if (seen.length === 1) throw new Error('boom');
  }, async () => {
    await publish(AMQP_URL, q, 'r');
    await waitFor(() => seen.length >= 2);
    await sleep(300);
    expect(seen.length).toBe(2);
    expect(await failedCount(q + '.failed')).toBe(0);
  });
});

it('maxAttempts. denemede başarılı olan mesaj .failed kuyruğuna gitmez ve handler o mesaj için tam maxAttempts kez çağrılır', async () => {
  const q = qname('lastok');
  const seen: string[] = [];
  await withConsumer(q, 3, async (b) => {
    seen.push(b);
    if (seen.length <= 2) throw new Error('boom');
  }, async () => {
    await publish(AMQP_URL, q, 'z');
    await waitFor(() => seen.length >= 3);
    await sleep(300);
    expect(seen.length).toBe(3);
    expect(await failedCount(q + '.failed')).toBe(0);
  });
});

it('her zaman hata veren mesaj için handler tam maxAttempts kez çağrılır ve sonra tekrar çağrılmaz', async () => {
  const q = qname('always');
  const seen: string[] = [];
  await withConsumer(q, 3, async (b) => {
    seen.push(b);
    throw new Error('boom');
  }, async () => {
    await publish(AMQP_URL, q, 'bad');
    await waitFor(() => seen.length >= 3);
    await sleep(400);
    expect(seen.length).toBe(3);
  });
});

it('maxAttempts deneme başarısız olunca mesaj gövdesi değişmeden .failed kuyruğuna taşınır ve tekrar denenmez', async () => {
  const q = qname('move');
  const body = 'taşınacak ü 1 / 2';
  const seen: string[] = [];
  await withConsumer(q, 2, async (b) => {
    seen.push(b);
    throw new Error('boom');
  }, async () => {
    await publish(AMQP_URL, q, body);
    await waitFor(() => seen.length >= 2);
    await sleep(400);
    expect(seen.length).toBe(2);
    expect(await bodiesOf(q + '.failed')).toEqual([body]);
  });
});

it('maxAttempts=1 ise hata veren mesaj tek denemeden sonra .failed kuyruğuna gider', async () => {
  const q = qname('one');
  const seen: string[] = [];
  await withConsumer(q, 1, async (b) => {
    seen.push(b);
    throw new Error('boom');
  }, async () => {
    await publish(AMQP_URL, q, 'once');
    await waitFor(() => seen.length >= 1);
    await sleep(400);
    expect(seen).toEqual(['once']);
    expect(await bodiesOf(q + '.failed')).toEqual(['once']);
  });
});

it('başarısız bir mesaj kuyruktaki sonraki mesajların işlenmesini engellemez', async () => {
  const q = qname('noblock');
  const seen: string[] = [];
  await withConsumer(q, 2, async (b) => {
    seen.push(b);
    if (b === 'bad') throw new Error('boom');
  }, async () => {
    await publish(AMQP_URL, q, 'bad');
    await publish(AMQP_URL, q, 'good');
    await waitFor(() => seen.includes('good') && seen.filter((x) => x === 'bad').length >= 2);
    expect(seen.includes('good')).toBe(true);
    expect(seen.filter((x) => x === 'bad').length).toBe(2);
  });
});

it('deneme sayısı consumer yeniden başlatılsa da mesajla birlikte saklanır: iki tüketici toplam maxAttempts kez çağırır', async () => {
  const q = qname('restart');
  const seenA: string[] = [];
  const seenB: string[] = [];
  const a = new RetryingConsumer(AMQP_URL, q, 3);
  await a.start(async (b) => {
    seenA.push(b);
    throw new Error('boom');
  });
  await publish(AMQP_URL, q, 'persist');
  await waitFor(() => seenA.length >= 1);
  await a.stop();

  const b2 = new RetryingConsumer(AMQP_URL, q, 3);
  await b2.start(async (b) => {
    seenB.push(b);
    throw new Error('boom');
  });
  try {
    await waitFor(() => seenA.length + seenB.length >= 3);
    await sleep(400);
    expect(seenA.length + seenB.length).toBe(3);
    expect(await failedCount(q + '.failed')).toBe(1);
  } finally {
    await b2.stop();
  }
});
