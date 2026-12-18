import { describe, it, expect } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL } from './sandbox_services';
import { publish, RetryingConsumer } from './r8_retry_consumer';

const sleep = (ms: number) => new Promise<void>((r) => setTimeout(r, ms));

async function waitFor(cond: () => boolean | Promise<boolean>): Promise<void> {
  for (let i = 0; i < 500; i++) {
    if (await cond()) return;
    await sleep(20);
  }
  throw new Error('zaman aşımı');
}

async function depth(queue: string): Promise<number> {
  const conn: any = await amqp.connect(AMQP_URL);
  const ch: any = await conn.createChannel();
  const info: any = await ch.assertQueue(queue, { durable: true });
  await ch.close();
  await conn.close();
  return info.messageCount;
}

async function drain(queue: string): Promise<string[]> {
  const conn: any = await amqp.connect(AMQP_URL);
  const ch: any = await conn.createChannel();
  await ch.assertQueue(queue, { durable: true });
  const out: string[] = [];
  for (;;) {
    const m: any = await ch.get(queue, { noAck: true });
    if (!m) break;
    out.push(m.content.toString());
  }
  await ch.close();
  await conn.close();
  return out;
}

async function rawGet(queue: string): Promise<any> {
  const conn: any = await amqp.connect(AMQP_URL);
  const ch: any = await conn.createChannel();
  await ch.assertQueue(queue, { durable: true });
  const m: any = await ch.get(queue, { noAck: true });
  await ch.close();
  await conn.close();
  return m;
}

describe('publish', () => {
  it('publish gövdeyi değiştirmeden gönderir; tüketici aynı metni alır', async () => {
    expect(await publish(AMQP_URL, 'r8-p1', 'merhaba dünya')).toBeUndefined();
    const got: string[] = [];
    const c = new RetryingConsumer(AMQP_URL, 'r8-p1', 3);
    try {
      await c.start(async (body: string) => {
        got.push(body);
      });
      await waitFor(() => got.length === 1);
      expect(got).toEqual(['merhaba dünya']);
    } finally {
      await c.stop();
    }
  });

  it('publish mesajı kalıcı (deliveryMode 2) olarak gönderir', async () => {
    expect(await publish(AMQP_URL, 'r8-p2', 'x')).toBeUndefined();
    const m = await rawGet('r8-p2');
    expect(m).not.toBe(false);
    expect(m.content.toString()).toBe('x');
    expect(m.properties.deliveryMode).toBe(2);
  });

  it('publish çözüldüğünde mesaj kuyrukta görünür durumdadır (broker onayından sonra)', async () => {
    const result = await publish(AMQP_URL, 'r8-p3', 'onay');
    expect(result).toBeUndefined();
    expect(await depth('r8-p3')).toBe(1);
  });
});

describe('start ve tüketim', () => {
  it('start, kuyruğu ve `<kuyruk>.failed` kuyruğunu kalıcı olarak oluşturur; ikisi de başlangıçta boştur', async () => {
    const c = new RetryingConsumer(AMQP_URL, 'r8-s1', 3);
    try {
      expect(await c.start(async () => {})).toBeUndefined();
      expect(await depth('r8-s1')).toBe(0);
      expect(await depth('r8-s1.failed')).toBe(0);
    } finally {
      await c.stop();
    }
  });

  it('başarıyla işlenen mesaj handler tarafından bir kez alınır ve .failed kuyruğuna gitmez', async () => {
    await publish(AMQP_URL, 'r8-s2', 'a');
    await publish(AMQP_URL, 'r8-s2', 'b');
    const calls: string[] = [];
    const c = new RetryingConsumer(AMQP_URL, 'r8-s2', 3);
    try {
      await c.start(async (body: string) => {
        calls.push(body);
      });
      await waitFor(() => calls.length === 2);
      await sleep(200);
      expect(calls).toEqual(['a', 'b']);
      expect(await depth('r8-s2.failed')).toBe(0);
    } finally {
      await c.stop();
    }
  });

  it('handler her zaman hata verirse mesaj tam maxAttempts (3) kez çağrılır', async () => {
    await publish(AMQP_URL, 'r8-s3', 'x');
    const calls: string[] = [];
    const c = new RetryingConsumer(AMQP_URL, 'r8-s3', 3);
    try {
      await c.start(async (body: string) => {
        calls.push(body);
        throw new Error('hata');
      });
      await waitFor(async () => (await depth('r8-s3.failed')) === 1);
      await sleep(200);
      expect(calls.length).toBe(3);
    } finally {
      await c.stop();
    }
  });

  it('maxAttempts tükendikten sonra mesaj gövdesi değişmeden .failed kuyruğuna taşınır ve kuyrukta kalmaz', async () => {
    await publish(AMQP_URL, 'r8-s4', 'bozuk mesaj');
    const calls: string[] = [];
    const c = new RetryingConsumer(AMQP_URL, 'r8-s4', 3);
    try {
      await c.start(async (body: string) => {
        calls.push(body);
        throw new Error('hata');
      });
      await waitFor(async () => (await depth('r8-s4.failed')) === 1 && (await depth('r8-s4')) === 0);
      await sleep(200);
      expect(calls).toEqual(['bozuk mesaj', 'bozuk mesaj', 'bozuk mesaj']);
      expect(await drain('r8-s4.failed')).toEqual(['bozuk mesaj']);
      expect(await depth('r8-s4')).toBe(0);
    } finally {
      await c.stop();
    }
  });

  it('üçüncü denemede başarılı olan mesaj .failed kuyruğuna gitmez ve ana kuyrukta kalmaz', async () => {
    await publish(AMQP_URL, 'r8-s5', 'y');
    const calls: string[] = [];
    const c = new RetryingConsumer(AMQP_URL, 'r8-s5', 3);
    try {
      await c.start(async (body: string) => {
        calls.push(body);
        if (calls.length < 3) throw new Error('hata');
      });
      await waitFor(() => calls.length === 3);
      await sleep(200);
      expect(calls.length).toBe(3);
      expect(await depth('r8-s5.failed')).toBe(0);
      expect(await depth('r8-s5')).toBe(0);
    } finally {
      await c.stop();
    }
  });

  it('maxAttempts 1 iken başarısız mesaj bir kez çağrılır ve .failed kuyruğuna gider', async () => {
    await publish(AMQP_URL, 'r8-s6', 'tek');
    const calls: string[] = [];
    const c = new RetryingConsumer(AMQP_URL, 'r8-s6', 1);
    try {
      await c.start(async (body: string) => {
        calls.push(body);
        throw new Error('hata');
      });
      await waitFor(async () => (await depth('r8-s6.failed')) === 1);
      await sleep(200);
      expect(calls).toEqual(['tek']);
      expect(await drain('r8-s6.failed')).toEqual(['tek']);
    } finally {
      await c.stop();
    }
  });

  it('başarısız mesaj diğer mesajların işlenmesini engellemez', async () => {
    await publish(AMQP_URL, 'r8-s7', 'bad');
    await publish(AMQP_URL, 'r8-s7', 'good1');
    await publish(AMQP_URL, 'r8-s7', 'good2');
    const ok: string[] = [];
    const c = new RetryingConsumer(AMQP_URL, 'r8-s7', 2);
    try {
      await c.start(async (body: string) => {
        if (body === 'bad') throw new Error('hata');
        ok.push(body);
      });
      await waitFor(async () => (await depth('r8-s7.failed')) === 1);
      expect(ok).toEqual(['good1', 'good2']);
      expect(await drain('r8-s7.failed')).toEqual(['bad']);
    } finally {
      await c.stop();
    }
  });

  it('deneme sayısı yeniden başlatmadan sonra da korunur: başarısız denemeler mesaj başlıklarında tutulur ve toplam deneme maxAttempts sınırını aşmaz', async () => {
    await publish(AMQP_URL, 'r8-s8', 'kalıcı');
    const calls1: string[] = [];
    const c1 = new RetryingConsumer(AMQP_URL, 'r8-s8', 3);
    await c1.start(async (body: string) => {
      calls1.push(body);
      if (calls1.length === 1) throw new Error('hata');
      await new Promise<void>(() => {});
    });
    await waitFor(() => calls1.length === 2);
    await c1.stop();

    const calls2: string[] = [];
    const c2 = new RetryingConsumer(AMQP_URL, 'r8-s8', 3);
    try {
      await c2.start(async (body: string) => {
        calls2.push(body);
        throw new Error('hata');
      });
      await waitFor(async () => (await depth('r8-s8.failed')) === 1);
      await sleep(200);
      expect(calls2.length).toBe(2);
      expect(await drain('r8-s8.failed')).toEqual(['kalıcı']);
    } finally {
      await c2.stop();
    }
  });

  it('stop, başlatılmış bir tüketiciyi durdurur ve Promise<void> olarak çözülür', async () => {
    const c = new RetryingConsumer(AMQP_URL, 'r8-s9', 3);
    await c.start(async () => {});
    const result = await c.stop();
    expect(result).toBeUndefined();
  });
});
