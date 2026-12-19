import { describe, it, expect, afterEach } from 'vitest';
import amqp from 'amqplib';
import { SettingsHub } from './settings_hub';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';

const opened: Array<{ close(): Promise<void> }> = [];

afterEach(async () => {
  for (const h of opened.splice(0)) {
    await h.close();
  }
});

let seq = 0;
const base = Date.now();
function uniqueApp(): string {
  seq += 1;
  return 'a' + String(base) + 'x' + String(seq);
}

function wait(ms: number): Promise<void> {
  return new Promise<void>((resolve) => setTimeout(resolve, ms));
}

async function open(app: string): Promise<SettingsHub> {
  const h = new SettingsHub(DATABASE_URL, AMQP_URL, app);
  await h.init();
  opened.push(h);
  return h;
}

async function collect(app: string): Promise<{ messages: unknown[]; close(): Promise<void> }> {
  const conn = await amqp.connect(AMQP_URL);
  const ch = await conn.createChannel();
  const q = await ch.assertQueue('', { exclusive: true });
  await ch.bindQueue(q.queue, 'settings.' + app, '');
  const messages: unknown[] = [];
  await ch.consume(
    q.queue,
    (m: { content: Buffer } | null) => {
      if (m !== null) {
        messages.push(JSON.parse(m.content.toString()));
      }
    },
    { noAck: true }
  );
  const handle = {
    messages,
    close: async (): Promise<void> => {
      await ch.close();
      await conn.close();
    }
  };
  opened.push(handle);
  return handle;
}

async function publishRaw(app: string, body: string): Promise<void> {
  const conn = await amqp.connect(AMQP_URL);
  const ch = await conn.createChannel();
  ch.publish('settings.' + app, '', Buffer.from(body));
  await ch.close();
  await conn.close();
}

describe('init', () => {
  it('init, tabloları kurar ve başka kopyanın kaydettiği bütün ayarları belleğe alır', async () => {
    const app = uniqueApp();
    const b = await open(app);
    await b.set('a', '1');
    await b.set('b', '2');
    const a = await open(app);
    expect(a.all()).toEqual({ a: '1', b: '2' });
  });

  it('init, ayarı kaldırılmış (unset) anahtarları belleğe almaz', async () => {
    const app = uniqueApp();
    const b = await open(app);
    await b.set('x', 'v');
    expect(await b.unset('x')).toBe(true);
    const a = await open(app);
    expect(a.all()).toEqual({});
  });

  it('init, tablolar zaten varken de çalışır', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    expect(await b.sync()).toEqual([]);
    expect(await a.sync()).toEqual([]);
  });

  it('init bittikten hemen sonra yapılan değişiklik sync ile alınır', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await b.set('late', 'v');
    await wait(300);
    expect(await a.sync()).toEqual(['late']);
    expect(a.get('late')).toBe('v');
  });

  it('Farklı uygulamaların ayarları, sürümleri ve duyuruları birbirinden bağımsızdır', async () => {
    const appX = uniqueApp();
    const appY = uniqueApp();
    const x = await open(appX);
    const y = await open(appY);
    expect(await x.set('k', '1')).toBe(1);
    expect(y.get('k')).toBeUndefined();
    expect(await y.set('k', '2')).toBe(1);
    expect(x.get('k')).toBe('1');
    await wait(300);
    expect(await x.sync()).toEqual([]);
    expect(await y.sync()).toEqual([]);
  });
});

describe('get and all', () => {
  it('get, tanımsız anahtar için undefined döner', async () => {
    const a = await open(uniqueApp());
    expect(a.get('missing')).toBeUndefined();
  });

  it('get, sync çağrılmadan başka kopyanın değişikliğini görmez', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await b.set('k', 'v');
    await wait(300);
    expect(a.get('k')).toBeUndefined();
    await a.sync();
    expect(a.get('k')).toBe('v');
  });

  it('all, tüm güncel ayarları anahtar-değer kaydı olarak döner', async () => {
    const a = await open(uniqueApp());
    await a.set('a', '1');
    await a.set('b', '2');
    await a.unset('a');
    expect(a.all()).toEqual({ b: '2' });
  });
});

describe('set', () => {
  it('set, yeni anahtarın ilk sürümünü 1 döner', async () => {
    const a = await open(uniqueApp());
    expect(await a.set('k', 'v')).toBe(1);
    expect(await a.set('other', 'v')).toBe(1);
  });

  it('set, her değişiklikte sürümü 1 artırır, aynı değer yazılsa bile', async () => {
    const a = await open(uniqueApp());
    expect(await a.set('k', 'x')).toBe(1);
    expect(await a.set('k', 'y')).toBe(2);
    expect(await a.set('k', 'y')).toBe(3);
  });

  it('set, her çağrıda {key, version} JSON duyurusu gönderir, değer aynı olsa bile', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const c = await collect(app);
    await a.set('k', 'v');
    await a.set('k', 'v');
    await wait(300);
    expect(c.messages).toEqual([{ key: 'k', version: 1 }, { key: 'k', version: 2 }]);
  });

  it('unset sonrası aynı anahtarın set sürümü önceki sürüm + 2 olur', async () => {
    const a = await open(uniqueApp());
    expect(await a.set('k', 'a')).toBe(1);
    expect(await a.unset('k')).toBe(true);
    expect(await a.set('k', 'b')).toBe(3);
  });

  it('set, boş anahtar için RangeError ile reddedilir', async () => {
    const a = await open(uniqueApp());
    await expect(a.set('', 'v')).rejects.toBeInstanceOf(RangeError);
  });

  it('set çağrıldığı anda, promise beklenmeden, kendi bellek değerini günceller; get hemen yeni değeri döner', async () => {
    const a = await open(uniqueApp());
    const p = a.set('k', 'v');
    expect(a.get('k')).toBe('v');
    expect(await p).toBe(1);
  });
});

describe('unset', () => {
  it('unset, ayarı kaldırır ve true döner; get ve all artık görmez', async () => {
    const a = await open(uniqueApp());
    await a.set('k', 'v');
    expect(await a.unset('k')).toBe(true);
    expect(a.get('k')).toBeUndefined();
    expect(a.all()).toEqual({});
  });

  it('unset, ayar yoksa false döner ve duyuru göndermez', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const c = await collect(app);
    expect(await a.unset('none')).toBe(false);
    await wait(300);
    expect(c.messages).toEqual([]);
  });

  it('unset, mevcut ayar için sürümü artırır ve duyuru gönderir', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const c = await collect(app);
    await a.set('k', 'a');
    await a.unset('k');
    await wait(300);
    expect(c.messages).toEqual([{ key: 'k', version: 1 }, { key: 'k', version: 2 }]);
  });
});

describe('sync', () => {
  it('sync, duyuru yokken boş dizi döner', async () => {
    const a = await open(uniqueApp());
    expect(await a.sync()).toEqual([]);
  });

  it('sync, değişen anahtarları alfabetik sırada döner', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await b.set('b', '1');
    await b.set('a', '1');
    await b.set('c', '1');
    await wait(300);
    expect(await a.sync()).toEqual(['a', 'b', 'c']);
  });

  it('sync, kendi yaptığı değişiklikleri listelemez', async () => {
    const app = uniqueApp();
    const a = await open(app);
    await a.set('own', '1');
    await wait(300);
    expect(await a.sync()).toEqual([]);
  });

  it('sync, aynı değişikliği ikinci kez listelemez', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await b.set('k', 'x');
    await wait(300);
    expect(await a.sync()).toEqual(['k']);
    expect(await a.sync()).toEqual([]);
  });

  it('sync, başka kopyanın unset ettiği anahtarı listeler ve bellekten kaldırır', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await b.set('k', 'x');
    await wait(300);
    expect(await a.sync()).toEqual(['k']);
    expect(a.get('k')).toBe('x');
    expect(await b.unset('k')).toBe(true);
    await wait(300);
    expect(await a.sync()).toEqual(['k']);
    expect(a.get('k')).toBeUndefined();
  });

  it('sync, değeri değişmeyen anahtarı listelemez', async () => {
    const app = uniqueApp();
    const b = await open(app);
    await b.set('k', 'x');
    const a = await open(app);
    await b.set('k', 'x');
    await wait(300);
    expect(await a.sync()).toEqual([]);
  });

  it('sync, veritabanındaki güncel değeri belleğe alır', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await b.set('k', 'x');
    await b.set('k', 'y');
    await wait(300);
    await a.sync();
    expect(a.get('k')).toBe('y');
  });

  it('bozuk duyurular yok sayılır, sonraki geçerli duyuru işlenir', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await publishRaw(app, '{bozuk');
    await publishRaw(app, '{"key":5,"version":1}');
    await publishRaw(app, '{"version":1}');
    await wait(300);
    expect(await a.sync()).toEqual([]);
    await b.set('ok', '1');
    await wait(300);
    expect(await a.sync()).toEqual(['ok']);
  });

  it('dış programın gönderdiği biçimde duyuru işlenir', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await b.set('ext', 'v');
    await publishRaw(app, '{"key":"ext","version":7}');
    await wait(300);
    expect(await a.sync()).toEqual(['ext']);
    expect(a.get('ext')).toBe('v');
  });
});

describe('close', () => {
  it('close, kapanan kopyanın dinleme kuyruğunu bırakmaz: kapandıktan sonra gelen duyuru hiçbir kuyruğa ulaşmaz', async () => {
    const app = uniqueApp();
    const h = new SettingsHub(DATABASE_URL, AMQP_URL, app);
    await h.init();
    const conn = await amqp.connect(AMQP_URL);
    const ch = await conn.createConfirmChannel();
    const returned: unknown[] = [];
    ch.on('return', (m: { content: Buffer }) => {
      returned.push(m.content.toString());
    });
    ch.publish('settings.' + app, '', Buffer.from('{"key":"x","version":1}'), { mandatory: true });
    await ch.waitForConfirms();
    await wait(200);
    expect(returned).toEqual([]);
    await h.close();
    ch.publish('settings.' + app, '', Buffer.from('{"key":"x","version":2}'), { mandatory: true });
    await ch.waitForConfirms();
    await wait(200);
    expect(returned.length).toBe(1);
    await ch.close();
    await conn.close();
  });
});

describe('convergence', () => {
  it('iki kopya aynı anahtarı aynı anda değiştirince iki farklı sürüm oluşur', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    const versions = await Promise.all([a.set('k', 'a'), b.set('k', 'b')]);
    expect([...versions].sort((x, y) => x - y)).toEqual([1, 2]);
  });

  it('sync sonrası bütün kopyalar veritabanındaki son değerde birleşir', async () => {
    const app = uniqueApp();
    const a = await open(app);
    const b = await open(app);
    await Promise.all([a.set('k', 'a'), b.set('k', 'b')]);
    await wait(300);
    await a.sync();
    await b.sync();
    const c = await open(app);
    expect(a.get('k')).toBe(c.get('k'));
    expect(b.get('k')).toBe(c.get('k'));
    expect(['a', 'b']).toContain(c.get('k'));
  });
});
