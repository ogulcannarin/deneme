import { describe, it, expect, beforeEach, afterEach } from 'vitest';
import amqp from 'amqplib';
import { OrderOutbox } from './r8_outbox';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';

let seq = 0;
const newQueue = (): string => {
  seq += 1;
  return `r8_queue_${seq}`;
};

interface ReadMsg {
  data: Record<string, unknown>;
  deliveryMode: unknown;
}

async function readQueue(queue: string): Promise<ReadMsg[]> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createChannel();
    await ch.assertQueue(queue, { durable: true });
    const out: ReadMsg[] = [];
    for (;;) {
      const m = await ch.get(queue, { noAck: true });
      if (m === false) break;
      out.push({
        data: JSON.parse(m.content.toString()) as Record<string, unknown>,
        deliveryMode: m.properties.deliveryMode,
      });
    }
    return out;
  } finally {
    await conn.close();
  }
}

function wrongPasswordUrl(): string {
  const u = new URL(AMQP_URL);
  u.password = 'wrong-password-r8';
  return u.toString();
}

let outbox: OrderOutbox;
let queue: string;

beforeEach(async () => {
  queue = newQueue();
  outbox = new OrderOutbox(DATABASE_URL, AMQP_URL, queue);
  await outbox.init();
  await outbox.relayOnce();
});

afterEach(async () => {
  await outbox.close();
});

describe('init', () => {
  it('init orders ve events tablolarını oluşturur ve Promise<void> (undefined) döner', async () => {
    const fresh = new OrderOutbox(DATABASE_URL, AMQP_URL, newQueue());
    try {
      await expect(fresh.init()).resolves.toBeUndefined();
      expect(await fresh.pendingCount()).toBe(0);
    } finally {
      await fresh.close();
    }
  });

  it('init tablolar zaten varken tekrar çağrılınca hata vermez', async () => {
    await expect(outbox.init()).resolves.toBeUndefined();
    const id = await outbox.placeOrder('ayse', 12);
    expect(typeof id).toBe('number');
  });
});

describe('placeOrder', () => {
  it('placeOrder pozitif bir sayı olan sipariş id si döner', async () => {
    const id = await outbox.placeOrder('ali', 100);
    expect(typeof id).toBe('number');
    expect(Number.isInteger(id)).toBe(true);
    expect(id).toBeGreaterThan(0);
  });

  it('placeOrder her yeni sipariş için farklı id döner', async () => {
    const a = await outbox.placeOrder('ali', 100);
    const b = await outbox.placeOrder('ali', 100);
    expect(b).not.toBe(a);
  });

  it('placeOrder her sipariş için bir yayınlanmamış olay ekler', async () => {
    expect(await outbox.pendingCount()).toBe(0);
    await outbox.placeOrder('ali', 100);
    expect(await outbox.pendingCount()).toBe(1);
    await outbox.placeOrder('veli', 200);
    expect(await outbox.pendingCount()).toBe(2);
  });

  it('total 1 kabul edilir', async () => {
    const id = await outbox.placeOrder('ali', 1);
    expect(typeof id).toBe('number');
    expect(await outbox.pendingCount()).toBe(1);
  });

  it('total 0 RangeError ile reddedilir', async () => {
    await expect(outbox.placeOrder('ali', 0)).rejects.toThrow(RangeError);
  });

  it('total -1 RangeError ile reddedilir', async () => {
    await expect(outbox.placeOrder('ali', -1)).rejects.toThrow(RangeError);
  });

  it('total 1.5 RangeError ile reddedilir', async () => {
    await expect(outbox.placeOrder('ali', 1.5)).rejects.toThrow(RangeError);
  });

  it('total NaN RangeError ile reddedilir', async () => {
    await expect(outbox.placeOrder('ali', NaN)).rejects.toThrow(RangeError);
  });

  it('reddedilen placeOrder ne olay ne sipariş bırakır: pendingCount değişmez', async () => {
    await outbox.placeOrder('ali', 100);
    await expect(outbox.placeOrder('ali', 0)).rejects.toThrow(RangeError);
    await expect(outbox.placeOrder('ali', 2.5)).rejects.toThrow(RangeError);
    expect(await outbox.pendingCount()).toBe(1);
  });

  it('placeOrder RabbitMQ erişilemezken de başarılı olur', async () => {
    const offline = new OrderOutbox(DATABASE_URL, wrongPasswordUrl(), queue);
    try {
      await offline.init();
      const id = await offline.placeOrder('ali', 7);
      expect(typeof id).toBe('number');
      expect(await outbox.pendingCount()).toBe(1);
    } finally {
      await offline.close();
    }
  });
});

describe('olay mesajı', () => {
  it('olay mesajı tam olarak type, orderId, customer, total alanlarını taşır ve type order.placed dır', async () => {
    const id = await outbox.placeOrder('ayse', 55);
    await outbox.relayOnce();
    const msgs = (await readQueue(queue)).filter((m) => m.data.orderId === id);
    expect(msgs.length).toBe(1);
    expect(Object.keys(msgs[0].data).sort()).toEqual(['customer', 'orderId', 'total', 'type']);
    expect(msgs[0].data.type).toBe('order.placed');
  });

  it('olay mesajındaki orderId, customer ve total siparişle eşleşir', async () => {
    const id = await outbox.placeOrder('ayse', 55);
    await outbox.relayOnce();
    const msgs = (await readQueue(queue)).filter((m) => m.data.orderId === id);
    expect(msgs.length).toBe(1);
    expect(msgs[0].data.orderId).toBe(id);
    expect(msgs[0].data.customer).toBe('ayse');
    expect(msgs[0].data.total).toBe(55);
  });

  it('olay mesajı kalıcı (deliveryMode 2) olarak gönderilir', async () => {
    const id = await outbox.placeOrder('ayse', 55);
    await outbox.relayOnce();
    const msgs = (await readQueue(queue)).filter((m) => m.data.orderId === id);
    expect(msgs.length).toBe(1);
    expect(msgs[0].deliveryMode).toBe(2);
  });
});

describe('relayOnce', () => {
  it('relayOnce yayınlanmamış olayları sipariş sırasıyla yayınlar', async () => {
    const ids: number[] = [];
    ids.push(await outbox.placeOrder('ann', 10));
    ids.push(await outbox.placeOrder('bob', 20));
    ids.push(await outbox.placeOrder('cy', 30));
    await outbox.relayOnce();
    const msgs = (await readQueue(queue)).filter((m) => ids.includes(m.data.orderId as number));
    expect(msgs.map((m) => m.data.orderId)).toEqual(ids);
  });

  it('relayOnce yayınladığı olay sayısını döner', async () => {
    await outbox.placeOrder('ann', 10);
    await outbox.placeOrder('bob', 20);
    await outbox.placeOrder('cy', 30);
    expect(await outbox.relayOnce()).toBe(3);
  });

  it('relayOnce yayınladıktan sonra pendingCount 0 olur', async () => {
    await outbox.placeOrder('ann', 10);
    await outbox.placeOrder('bob', 20);
    await outbox.relayOnce();
    expect(await outbox.pendingCount()).toBe(0);
  });

  it('ikinci relayOnce yeni olay yoksa 0 döner ve mesaj göndermez', async () => {
    await outbox.placeOrder('ann', 10);
    expect(await outbox.relayOnce()).toBe(1);
    await readQueue(queue);
    expect(await outbox.relayOnce()).toBe(0);
    expect(await readQueue(queue)).toEqual([]);
  });

  it('hiç olay yokken relayOnce 0 döner', async () => {
    expect(await outbox.relayOnce()).toBe(0);
  });

  it('RabbitMQ yanlış parolayla reddedilirse relayOnce hata ile reddedilir ve olaylar yayınlanmamış kalır', async () => {
    await outbox.placeOrder('ann', 10);
    await outbox.placeOrder('bob', 20);
    const bad = new OrderOutbox(DATABASE_URL, wrongPasswordUrl(), queue);
    try {
      await expect(bad.relayOnce()).rejects.toThrow(Error);
    } finally {
      await bad.close();
    }
    expect(await outbox.pendingCount()).toBe(2);
  });

  it('başarısız relayOnce sonrası başarılı relayOnce kalan olayları yayınlar', async () => {
    const ids: number[] = [];
    ids.push(await outbox.placeOrder('ann', 10));
    ids.push(await outbox.placeOrder('bob', 20));
    const bad = new OrderOutbox(DATABASE_URL, wrongPasswordUrl(), queue);
    try {
      await expect(bad.relayOnce()).rejects.toThrow(Error);
    } finally {
      await bad.close();
    }
    expect(await outbox.relayOnce()).toBe(2);
    expect(await outbox.pendingCount()).toBe(0);
    const msgs = (await readQueue(queue)).filter((m) => ids.includes(m.data.orderId as number));
    expect(msgs.map((m) => m.data.orderId)).toEqual(ids);
  });
});

describe('close', () => {
  it('close çağrısı RabbitMQ kullanıldıktan sonra Promise<void> ile çözülür', async () => {
    const o = new OrderOutbox(DATABASE_URL, AMQP_URL, newQueue());
    try {
      await o.init();
      await o.placeOrder('ali', 3);
      await o.relayOnce();
      await expect(o.close()).resolves.toBeUndefined();
    } finally {
      await o.close().catch(() => undefined);
    }
  });
});
