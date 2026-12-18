import { describe, it, expect, beforeEach } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { OrderOutbox } from './r8_outbox';

const BAD_AMQP_URL = 'amqp://guest:wrong-password@127.0.0.1:1';
let queueCounter = 0;
function newQueue(): string {
  queueCounter += 1;
  return 'r8_queue_' + queueCounter;
}

async function drain(queue: string): Promise<{ body: any; deliveryMode: unknown }[]> {
  const conn: any = await amqp.connect(AMQP_URL);
  const ch: any = await conn.createChannel();
  const out: { body: any; deliveryMode: unknown }[] = [];
  try {
    await ch.assertQueue(queue, { durable: true });
    for (;;) {
      const m: any = await ch.get(queue, { noAck: true });
      if (m === false) break;
      out.push({ body: JSON.parse(m.content.toString('utf8')), deliveryMode: m.properties.deliveryMode });
    }
  } finally {
    await ch.close();
    await conn.close();
  }
  return out;
}

async function openOutbox(amqpUrl: string, queue: string): Promise<OrderOutbox> {
  const ob = new OrderOutbox(DATABASE_URL, amqpUrl, queue);
  await ob.init();
  return ob;
}

// Publishes every event left over by earlier tests, so each test starts with no pending events.
async function flushPending(): Promise<void> {
  const ob = new OrderOutbox(DATABASE_URL, AMQP_URL, newQueue());
  try {
    await ob.init();
    for (let i = 0; i < 100; i++) {
      if ((await ob.relayOnce()) === 0) break;
    }
  } finally {
    await ob.close();
  }
}

beforeEach(async () => {
  await flushPending();
});

describe('init', () => {
  it('init tablolari olusturur: init sonrasi placeOrder id dondurur ve pendingCount 1 artar', async () => {
    const ob = new OrderOutbox(DATABASE_URL, AMQP_URL, newQueue());
    try {
      await expect(ob.init()).resolves.toBeUndefined();
      const before = await ob.pendingCount();
      const id = await ob.placeOrder('Ali', 10);
      expect(typeof id).toBe('number');
      expect(await ob.pendingCount()).toBe(before + 1);
    } finally {
      await ob.close();
    }
  });

  it('init tablolar zaten varken tekrar cagrilinca hata vermez', async () => {
    const ob = new OrderOutbox(DATABASE_URL, AMQP_URL, newQueue());
    try {
      await ob.init();
      await expect(ob.init()).resolves.toBeUndefined();
      const id = await ob.placeOrder('Ali', 10);
      expect(typeof id).toBe('number');
    } finally {
      await ob.close();
    }
  });
});

describe('placeOrder', () => {
  it('placeOrder siparis id sini sayi olarak dondurur ve iki siparisin id leri farklidir', async () => {
    const ob = await openOutbox(AMQP_URL, newQueue());
    try {
      const a = await ob.placeOrder('Ali', 10);
      const b = await ob.placeOrder('Veli', 20);
      expect(typeof a).toBe('number');
      expect(typeof b).toBe('number');
      expect(a).not.toBe(b);
    } finally {
      await ob.close();
    }
  });

  it('placeOrder siparisi ve olayi ayni islemde yazar: basarili cagri pendingCount degerini 1 artirir', async () => {
    const ob = await openOutbox(AMQP_URL, newQueue());
    try {
      const before = await ob.pendingCount();
      await ob.placeOrder('Ali', 10);
      expect(await ob.pendingCount()).toBe(before + 1);
      await ob.placeOrder('Veli', 20);
      expect(await ob.pendingCount()).toBe(before + 2);
    } finally {
      await ob.close();
    }
  });

  it('placeOrder RabbitMQ ya baglanmadan calisir: yanlis AMQP adresiyle siparis kabul edilir', async () => {
    const ob = await openOutbox(BAD_AMQP_URL, newQueue());
    try {
      const before = await ob.pendingCount();
      const id = await ob.placeOrder('Ali', 10);
      expect(typeof id).toBe('number');
      expect(await ob.pendingCount()).toBe(before + 1);
    } finally {
      await ob.close();
    }
  });

  it('total pozitif tam sayi degilse placeOrder Error ile reddedilir ve olay yazilmaz: pendingCount ve relayOnce sonucu degismez', async () => {
    const q = newQueue();
    const ob = await openOutbox(AMQP_URL, q);
    try {
      const before = await ob.pendingCount();
      for (const bad of [0, -5, 2.5, NaN, Infinity]) {
        await expect(ob.placeOrder('Ali', bad)).rejects.toThrow(Error);
      }
      expect(await ob.pendingCount()).toBe(before);
      expect(await ob.relayOnce()).toBe(0);
      expect(await drain(q)).toHaveLength(0);
    } finally {
      await ob.close();
    }
  });

  it('total 1 kabul edilir: pozitif tam sayinin alt siniri siparis olarak yazilir ve pendingCount 1 artar', async () => {
    const ob = await openOutbox(AMQP_URL, newQueue());
    try {
      const before = await ob.pendingCount();
      const id = await ob.placeOrder('Ali', 1);
      expect(typeof id).toBe('number');
      expect(await ob.pendingCount()).toBe(before + 1);
    } finally {
      await ob.close();
    }
  });
});

describe('pendingCount', () => {
  it('pendingCount hic olay yokken 0 doner', async () => {
    const ob = await openOutbox(AMQP_URL, newQueue());
    try {
      expect(await ob.pendingCount()).toBe(0);
    } finally {
      await ob.close();
    }
  });

  it('pendingCount yayinlanmamis olaylari sayar: iki siparisten sonra 2, relayOnce sonrasi 0', async () => {
    const q = newQueue();
    const ob = await openOutbox(AMQP_URL, q);
    try {
      await ob.placeOrder('Ali', 10);
      await ob.placeOrder('Veli', 20);
      expect(await ob.pendingCount()).toBe(2);
      await ob.relayOnce();
      expect(await ob.pendingCount()).toBe(0);
    } finally {
      await ob.close();
    }
  });
});

describe('relayOnce', () => {
  it('relayOnce tum yayinlanmamis olaylari siparis sirasiyla yayinlar ve yayinlanan sayisini dondurur (queue argumani kuyruk adidir)', async () => {
    const q = newQueue();
    const ob = await openOutbox(AMQP_URL, q);
    try {
      const a = await ob.placeOrder('Ali', 10);
      const b = await ob.placeOrder('Veli', 20);
      const c = await ob.placeOrder('Ayse', 30);
      expect(await ob.relayOnce()).toBe(3);
      const msgs = await drain(q);
      expect(msgs.map((m) => m.body.orderId)).toEqual([a, b, c]);
    } finally {
      await ob.close();
    }
  });

  it('relayOnce her mesaji JSON {type:order.placed, orderId, customer, total} olarak gonderir', async () => {
    const q = newQueue();
    const ob = await openOutbox(AMQP_URL, q);
    try {
      const id = await ob.placeOrder('Ayse', 250);
      await ob.relayOnce();
      const msgs = await drain(q);
      expect(msgs).toHaveLength(1);
      expect(msgs[0].body).toEqual({ type: 'order.placed', orderId: id, customer: 'Ayse', total: 250 });
    } finally {
      await ob.close();
    }
  });

  it('relayOnce mesajlari kalici (persistent) gonderir ve kuyrugu durable olarak ilan eder', async () => {
    const q = newQueue();
    const ob = await openOutbox(AMQP_URL, q);
    try {
      await ob.placeOrder('Ayse', 250);
      await ob.relayOnce();
      const msgs = await drain(q);
      expect(msgs).toHaveLength(1);
      expect(msgs[0].deliveryMode).toBe(2);
      const conn: any = await amqp.connect(AMQP_URL);
      try {
        const ch: any = await conn.createChannel();
        const info: any = await ch.assertQueue(q, { durable: true });
        expect(info.queue).toBe(q);
        await ch.close();
      } finally {
        await conn.close();
      }
    } finally {
      await ob.close();
    }
  });

  it('ikinci relayOnce yeni olay yoksa 0 doner ve tekrar mesaj gondermez', async () => {
    const q = newQueue();
    const ob = await openOutbox(AMQP_URL, q);
    try {
      await ob.placeOrder('Ali', 10);
      expect(await ob.relayOnce()).toBe(1);
      expect(await ob.relayOnce()).toBe(0);
      const msgs = await drain(q);
      expect(msgs).toHaveLength(1);
    } finally {
      await ob.close();
    }
  });

  it('RabbitMQ ya ulasilamazsa relayOnce reddedilir ve olaylar yayinlanmamis kalir', async () => {
    const q = newQueue();
    const good = await openOutbox(AMQP_URL, q);
    const broken = new OrderOutbox(DATABASE_URL, BAD_AMQP_URL, q);
    try {
      await good.placeOrder('Ali', 100);
      const before = await good.pendingCount();
      await expect(broken.relayOnce()).rejects.toThrow(Error);
      expect(await good.pendingCount()).toBe(before);
    } finally {
      await broken.close();
      await good.close();
    }
  });

  it('baglanti hatasindan sonra basarili relayOnce bekleyen olaylari yayinlar', async () => {
    const q = newQueue();
    const good = await openOutbox(AMQP_URL, q);
    const broken = new OrderOutbox(DATABASE_URL, BAD_AMQP_URL, q);
    try {
      const id = await good.placeOrder('Ali', 100);
      await expect(broken.relayOnce()).rejects.toThrow(Error);
      expect(await good.relayOnce()).toBe(1);
      const msgs = await drain(q);
      expect(msgs).toHaveLength(1);
      expect(msgs[0].body.orderId).toBe(id);
      expect(await good.pendingCount()).toBe(0);
    } finally {
      await broken.close();
      await good.close();
    }
  });
});

describe('close', () => {
  it('close veritabani ve RabbitMQ baglantilarini kapatip undefined ile cozulur', async () => {
    const ob = await openOutbox(AMQP_URL, newQueue());
    await expect(ob.close()).resolves.toBeUndefined();
  });
});
