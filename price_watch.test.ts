import { describe, it, expect } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { PriceWatch } from './price_watch';

type Alert = { customer: string; product: string; price: number };

let shopCounter = 0;
let cleanups: Array<() => Promise<void>> = [];

function newShop(): string {
  shopCounter += 1;
  return 'sh' + shopCounter;
}

async function instance(shop: string): Promise<PriceWatch> {
  const pw = new PriceWatch(DATABASE_URL, AMQP_URL, shop);
  await pw.init();
  cleanups.push(() => pw.close());
  return pw;
}

async function run(body: (shop: string, pw: PriceWatch) => Promise<void>): Promise<void> {
  const shop = newShop();
  cleanups = [];
  try {
    const pw = await instance(shop);
    await body(shop, pw);
  } finally {
    const list = cleanups.reverse();
    cleanups = [];
    for (const c of list) {
      await c().catch(() => undefined);
    }
  }
}

async function publishRaw(shop: string, text: string): Promise<void> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createConfirmChannel();
    ch.sendToQueue('prices.' + shop, Buffer.from(text));
    await ch.waitForConfirms();
    await ch.close();
  } finally {
    await conn.close();
  }
}

function publish(shop: string, body: object): Promise<void> {
  return publishRaw(shop, JSON.stringify(body));
}

async function tap(shop: string): Promise<() => Promise<Alert[]>> {
  const conn = await amqp.connect(AMQP_URL);
  cleanups.push(() => conn.close());
  const ch = await conn.createChannel();
  const q = await ch.assertQueue('', { exclusive: true });
  await ch.bindQueue(q.queue, 'alerts.' + shop, '');
  return async () => {
    const out: Alert[] = [];
    for (;;) {
      const m = await ch.get(q.queue, { noAck: true });
      if (m === false) break;
      out.push(JSON.parse(m.content.toString()) as Alert);
    }
    return out;
  };
}

async function depth(shop: string): Promise<number> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createChannel();
    const q = await ch.checkQueue('prices.' + shop);
    return q.messageCount;
  } finally {
    await conn.close();
  }
}

it('init tekrar çağrılınca hata vermez ve istekler saklanmaya devam eder', () =>
  run(async (shop, pw) => {
    await expect(pw.init()).resolves.toBeUndefined();
    await pw.watch('c', 'p', 5);
    expect(await pw.watchers('p')).toEqual([{ customer: 'c', target: 5 }]);
    expect(shop.length).toBeGreaterThan(0);
  }));

it('init prices.<shop> kuyruğunu argümansız ve kalıcı (durable) olarak tanımlar', () =>
  run(async (shop) => {
    const conn = await amqp.connect(AMQP_URL);
    cleanups.push(() => conn.close());
    const ok = await conn.createChannel();
    await expect(ok.checkQueue('prices.' + shop)).resolves.toMatchObject({ queue: 'prices.' + shop });
    const notDurable = await conn.createChannel();
    notDurable.on('error', () => undefined);
    await expect(notDurable.assertQueue('prices.' + shop, { durable: false })).rejects.toBeInstanceOf(Error);
    const withArgs = await conn.createChannel();
    withArgs.on('error', () => undefined);
    await expect(withArgs.assertQueue('prices.' + shop, { durable: true, arguments: { 'x-max-length': 1 } })).rejects.toBeInstanceOf(Error);
  }));

it('init alerts.<shop> exchange değerini kalıcı fanout olarak tanımlar', () =>
  run(async (shop) => {
    const conn = await amqp.connect(AMQP_URL);
    cleanups.push(() => conn.close());
    const ok = await conn.createChannel();
    await expect(ok.checkExchange('alerts.' + shop)).resolves.toBeDefined();
    const wrongType = await conn.createChannel();
    wrongType.on('error', () => undefined);
    await expect(wrongType.assertExchange('alerts.' + shop, 'direct', { durable: true })).rejects.toBeInstanceOf(Error);
    const notDurable = await conn.createChannel();
    notDurable.on('error', () => undefined);
    await expect(notDurable.assertExchange('alerts.' + shop, 'fanout', { durable: false })).rejects.toBeInstanceOf(Error);
  }));

it('bir mağazanın istekleri başka mağazada görünmez', () =>
  run(async (shop, pw) => {
    const other = await instance(shop + 'x');
    await pw.watch('c', 'p', 10);
    expect(await other.watchers('p')).toEqual([]);
    expect(await other.lastPrice('p')).toBeNull();
  }));

it('bir mağazanın fiyat mesajı başka mağazanın isteklerini uyarmaz ve fiyatını değiştirmez', () =>
  run(async (shop, pw) => {
    const other = await instance(shop + 'x');
    const drain = await tap(shop + 'x');
    await other.watch('c', 'p', 10);
    await publish(shop, { product: 'p', price: 5, seq: 1 });
    expect(await pw.process()).toBe(0);
    expect(await drain()).toEqual([]);
    expect(await other.watchers('p')).toEqual([{ customer: 'c', target: 10 }]);
    expect(await other.lastPrice('p')).toBeNull();
    expect(await pw.lastPrice('p')).toBe(5);
  }));

it('watch hedef fiyatı kaydeder ve watchers bunu {customer, target} olarak döner', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    await pw.watch('c', 'p', 10);
    expect(await pw.watchers('p')).toEqual([{ customer: 'c', target: 10 }]);
  }));

it('aynı müşteri ve ürün için yeni watch eskisinin yerine geçer', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    await pw.watch('c', 'p', 10);
    await pw.watch('c', 'p', 30);
    expect(await pw.watchers('p')).toEqual([{ customer: 'c', target: 30 }]);
  }));

it('watch hedef 1 tam sayısını kabul eder', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    await pw.watch('c', 'p', 1);
    expect(await pw.watchers('p')).toEqual([{ customer: 'c', target: 1 }]);
  }));

it('watch hedef 0, negatif, kesirli, NaN ya da Infinity ise RangeError fırlatır ve hiçbir şey kaydetmez', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    for (const target of [0, -1, 1.5, NaN, Infinity]) {
      await expect(pw.watch('c', 'p', target)).rejects.toThrow(RangeError);
    }
    expect(await pw.watchers('p')).toEqual([]);
  }));

it('watch uyarı göndermez; istek bir sonraki fiyat mesajını bekler', () =>
  run(async (shop, pw) => {
    const drain = await tap(shop);
    await pw.watch('c', 'p', 10);
    expect(await drain()).toEqual([]);
    expect(await pw.watchers('p')).toEqual([{ customer: 'c', target: 10 }]);
  }));

it('unwatch var olan isteği kaldırır ve true döner, sonra aynı istek için false döner', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    await pw.watch('c', 'p', 10);
    expect(await pw.unwatch('c', 'p')).toBe(true);
    expect(await pw.unwatch('c', 'p')).toBe(false);
    expect(await pw.watchers('p')).toEqual([]);
  }));

it('unwatch olmayan bir istek için false döner', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    expect(await pw.unwatch('c', 'p')).toBe(false);
  }));

it('watchers müşteri adlarını düz string karşılaştırmasıyla sıralar (büyük harf önce gelir)', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    await pw.watch('b', 'p', 10);
    await pw.watch('B', 'p', 10);
    await pw.watch('a', 'p', 10);
    const names = (await pw.watchers('p')).map((w) => w.customer);
    expect(names).toEqual(['B', 'a', 'b']);
  }));

it('watchers yalnızca istenen ürünün isteklerini döner', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    await pw.watch('c', 'p1', 10);
    await pw.watch('d', 'p2', 20);
    expect(await pw.watchers('p1')).toEqual([{ customer: 'c', target: 10 }]);
  }));

it('istekler PostgreSQL veritabanında saklanır ve başka bir PriceWatch örneği aynı istekleri görür', () =>
  run(async (shop, pw) => {
    await pw.watch('c', 'p', 10);
    const other = await instance(shop);
    expect(await other.watchers('p')).toEqual([{ customer: 'c', target: 10 }]);
  }));

it('hiç fiyat işlenmemişse lastPrice null döner ve watch fiyat kaydetmez', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    expect(await pw.lastPrice('p')).toBeNull();
    await pw.watch('c', 'p', 10);
    expect(await pw.lastPrice('p')).toBeNull();
  }));

it('kimse izlemese de geçerli fiyat mesajı lastPrice değerini günceller', () =>
  run(async (shop, pw) => {
    await publish(shop, { product: 'q', price: 40, seq: 1 });
    expect(await pw.process()).toBe(0);
    expect(await pw.lastPrice('q')).toBe(40);
  }));

it('fiyat hedefe eşit ya da hedefin altındaysa istek uyarılır ve uyarı {customer, product, price} içerir', () =>
  run(async (shop, pw) => {
    const drain = await tap(shop);
    await pw.watch('c', 'p', 100);
    await pw.watch('d', 'p', 80);
    await publish(shop, { product: 'p', price: 80, seq: 1 });
    expect(await pw.process()).toBe(2);
    expect(await drain()).toEqual([
      { customer: 'c', product: 'p', price: 80 },
      { customer: 'd', product: 'p', price: 80 },
    ]);
    expect(await pw.watchers('p')).toEqual([]);
  }));

it('fiyat hedefin üstündeyse istek uyarılmaz ve bekleyen istek kalır', () =>
  run(async (shop, pw) => {
    const drain = await tap(shop);
    await pw.watch('c', 'p', 50);
    await publish(shop, { product: 'p', price: 51, seq: 1 });
    expect(await pw.process()).toBe(0);
    expect(await drain()).toEqual([]);
    expect(await pw.watchers('p')).toEqual([{ customer: 'c', target: 50 }]);
    expect(await pw.lastPrice('p')).toBe(51);
  }));

it('aynı fiyat mesajından doğan uyarılar müşteri adı sırasıyla yayınlanır', () =>
  run(async (shop, pw) => {
    const drain = await tap(shop);
    await pw.watch('carl', 'p', 100);
    await pw.watch('amy', 'p', 100);
    await pw.watch('bob', 'p', 100);
    await publish(shop, { product: 'p', price: 90, seq: 1 });
    expect(await pw.process()).toBe(3);
    const alerts = await drain();
    expect(alerts.map((a) => a.customer)).toEqual(['amy', 'bob', 'carl']);
    expect(alerts[0]).toEqual({ customer: 'amy', product: 'p', price: 90 });
  }));

it('process bu çağrıda yayınlanan uyarı sayısını döner', () =>
  run(async (shop, pw) => {
    await pw.watch('a', 'p', 60);
    await pw.watch('b', 'p', 40);
    await publish(shop, { product: 'p', price: 50, seq: 1 });
    await publish(shop, { product: 'p', price: 30, seq: 2 });
    expect(await pw.process()).toBe(2);
  }));

it('uyarılan istek silinir ve sonraki fiyat mesajlarında tekrar uyarılmaz', () =>
  run(async (shop, pw) => {
    const drain = await tap(shop);
    await pw.watch('c', 'p', 60);
    await publish(shop, { product: 'p', price: 50, seq: 1 });
    expect(await pw.process()).toBe(1);
    await publish(shop, { product: 'p', price: 40, seq: 2 });
    expect(await pw.process()).toBe(0);
    expect(await drain()).toHaveLength(1);
    expect(await pw.watchers('p')).toEqual([]);
  }));

it('seq önceki en büyük seq ile aynıysa mesaj etkisizdir', () =>
  run(async (shop, pw) => {
    await pw.watch('c', 'p', 60);
    await pw.watch('d', 'p', 45);
    await publish(shop, { product: 'p', price: 70, seq: 1 });
    expect(await pw.process()).toBe(0);
    await publish(shop, { product: 'p', price: 50, seq: 2 });
    expect(await pw.process()).toBe(1);
    await publish(shop, { product: 'p', price: 40, seq: 2 });
    expect(await pw.process()).toBe(0);
    expect(await pw.lastPrice('p')).toBe(50);
    expect(await pw.watchers('p')).toEqual([{ customer: 'd', target: 45 }]);
  }));

it('seq, o üründe işlenmiş en büyük seq değerinden küçükse mesaj etkisizdir', () =>
  run(async (shop, pw) => {
    await pw.watch('d', 'p', 45);
    await publish(shop, { product: 'p', price: 50, seq: 2 });
    expect(await pw.process()).toBe(0);
    await publish(shop, { product: 'p', price: 30, seq: 1 });
    expect(await pw.process()).toBe(0);
    expect(await pw.lastPrice('p')).toBe(50);
    expect(await pw.watchers('p')).toEqual([{ customer: 'd', target: 45 }]);
  }));

it('seq sırası bozuksa önce gelen büyük seq işlenir, sonra gelen küçük seq etkisiz kalır', () =>
  run(async (shop, pw) => {
    await pw.watch('d', 'p', 25);
    await publish(shop, { product: 'p', price: 30, seq: 3 });
    await publish(shop, { product: 'p', price: 20, seq: 2 });
    expect(await pw.process()).toBe(0);
    expect(await pw.lastPrice('p')).toBe(30);
    expect(await pw.watchers('p')).toEqual([{ customer: 'd', target: 25 }]);
  }));

it('kurala uymayan mesajlar atılır: process hata fırlatmaz, mesaj kuyruktan çıkar ve etkisi olmaz', () =>
  run(async (shop, pw) => {
    await pw.watch('c', 'p', 1);
    const bad = [
      `{not json`,
      `"p"`,
      `{"price":5,"seq":1}`,
      `{"product":7,"price":5,"seq":1}`,
      `{"product":"p","price":-1,"seq":1}`,
      `{"product":"p","price":1.5,"seq":1}`,
      `{"product":"p","price":"5","seq":1}`,
      `{"product":"p","price":5,"seq":0}`,
      `{"product":"p","price":5,"seq":1.5}`,
    ];
    for (const text of bad) {
      await publishRaw(shop, text);
    }
    expect(await pw.process()).toBe(0);
    expect(await pw.lastPrice('p')).toBeNull();
    expect(await pw.watchers('p')).toEqual([{ customer: 'c', target: 1 }]);
    expect(await depth(shop)).toBe(0);
  }));

it('mesajdaki fazla alanlar yok sayılır ve geçerli mesaj işlenir', () =>
  run(async (shop, pw) => {
    await publishRaw(shop, `{"product":"p","price":40,"seq":1,"note":"x"}`);
    expect(await pw.process()).toBe(0);
    expect(await pw.lastPrice('p')).toBe(40);
  }));

it('price 0 ve seq 1 geçerlidir; hedefi 1 olan istek price 0 ile uyarılır', () =>
  run(async (shop, pw) => {
    const drain = await tap(shop);
    await pw.watch('c', 'p', 1);
    await publish(shop, { product: 'p', price: 0, seq: 1 });
    expect(await pw.process()).toBe(1);
    expect(await drain()).toEqual([{ customer: 'c', product: 'p', price: 0 }]);
    expect(await pw.lastPrice('p')).toBe(0);
  }));

it('kuyruk boşken process beklemeden 0 döner', () =>
  run(async (shop, pw) => {
    expect(shop.length).toBeGreaterThan(0);
    expect(await pw.process()).toBe(0);
  }));

it('aynı anda çalışan iki process tek istek için tek uyarı gönderir', () =>
  run(async (shop, pw) => {
    const pw2 = await instance(shop);
    const drain = await tap(shop);
    await pw.watch('c', 'p', 10);
    await publish(shop, { product: 'p', price: 5, seq: 1 });
    const counts = await Promise.all([pw.process(), pw2.process()]);
    expect(counts[0] + counts[1]).toBe(1);
    expect(await drain()).toHaveLength(1);
  }));

it('işlenen fiyat mesajı process sonrası kuyrukta kalmaz', () =>
  run(async (shop, pw) => {
    await publish(shop, { product: 'p', price: 5, seq: 1 });
    await pw.process();
    expect(await pw.lastPrice('p')).toBe(5);
    expect(await depth(shop)).toBe(0);
  }));

it('close bağlantıları kapatır ve değer döndürmeden tamamlanır', () =>
  run(async (_shop, pw) => {
    await pw.watch('c', 'p', 1);
    expect(await pw.watchers('p')).toHaveLength(1);
    await expect(pw.close()).resolves.toBeUndefined();
  }));
