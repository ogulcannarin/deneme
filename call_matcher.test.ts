import { describe, it, expect, afterEach } from 'vitest';
import pg from 'pg';
import { DATABASE_URL } from './sandbox_services';
import { createCallMatcher } from './call_matcher';

const openPools: pg.Pool[] = [];
let counter = 0;

const wait = (ms: number) => new Promise<void>((resolve) => setTimeout(resolve, ms));

async function newSchema(): Promise<string> {
  counter += 1;
  const schema = `taxi_test_${counter}`;
  const admin = new pg.Pool({ connectionString: DATABASE_URL, max: 1 });
  try {
    await admin.query(`CREATE SCHEMA IF NOT EXISTS ${schema}`);
  } finally {
    await admin.end();
  }
  return schema;
}

function openPool(schema: string): pg.Pool {
  const pool = new pg.Pool({
    connectionString: DATABASE_URL,
    max: 4,
    options: `-c search_path=${schema}`,
  });
  openPools.push(pool);
  return pool;
}

async function setup(acceptTimeoutMs: number) {
  const schema = await newSchema();
  const pool = openPool(schema);
  const matcher = await createCallMatcher(pool, acceptTimeoutMs);
  return { schema, pool, matcher };
}

afterEach(async () => {
  while (openPools.length > 0) {
    const pool = openPools.pop();
    if (pool !== undefined) {
      await pool.end();
    }
  }
});

describe('createCallMatcher ve koordinat doğrulama', () => {
  it('acceptTimeoutMs 0, negatif veya NaN ise createCallMatcher TypeError verir', async () => {
    const pool = openPool(await newSchema());
    for (const bad of [0, -1, Number.NaN]) {
      const f = async () => createCallMatcher(pool, bad);
      await expect(f()).rejects.toThrow(TypeError);
    }
  });

  it('acceptTimeoutMs 1 kabul edilir ve dönen nesne addDriver fonksiyonu içerir', async () => {
    const pool = openPool(await newSchema());
    const matcher = await createCallMatcher(pool, 1);
    expect(typeof matcher.addDriver).toBe('function');
  });

  it('sürücü enlemi 90 ve -90 kabul edilir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('north', 90, 0);
    await matcher.addDriver('south', -90, 0);
    const result = await matcher.requestCall(89, 0);
    expect(result.driverId).toBe('north');
  });

  it('sürücü enlemi 90 değerinin üstü TypeError verir', async () => {
    const { matcher } = await setup(5000);
    const f = async () => matcher.addDriver('x', 90.5, 0);
    await expect(f()).rejects.toThrow(TypeError);
  });

  it('sürücü boylamı 180 kabul edilir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('east', 0, 180);
    const result = await matcher.requestCall(0, 179);
    expect(result.driverId).toBe('east');
  });

  it('sürücü boylamı 180.5 veya -180.5 TypeError verir', async () => {
    const { matcher } = await setup(5000);
    const high = async () => matcher.addDriver('x', 0, 180.5);
    const low = async () => matcher.addDriver('y', 0, -180.5);
    await expect(high()).rejects.toThrow(TypeError);
    await expect(low()).rejects.toThrow(TypeError);
  });

  it('sonlu olmayan sürücü koordinatı (NaN, Infinity) TypeError verir', async () => {
    const { matcher } = await setup(5000);
    const nan = async () => matcher.addDriver('x', Number.NaN, 0);
    const inf = async () => matcher.addDriver('y', 0, Number.POSITIVE_INFINITY);
    await expect(nan()).rejects.toThrow(TypeError);
    await expect(inf()).rejects.toThrow(TypeError);
  });

  it('yolcu koordinatı aralık dışı veya sonlu değilse requestCall TypeError verir', async () => {
    const { matcher } = await setup(5000);
    const lat = async () => matcher.requestCall(91, 0);
    const lng = async () => matcher.requestCall(0, -181);
    const nan = async () => matcher.requestCall(Number.NaN, 0);
    await expect(lat()).rejects.toThrow(TypeError);
    await expect(lng()).rejects.toThrow(TypeError);
    await expect(nan()).rejects.toThrow(TypeError);
  });
});

describe('çağrı eşleştirme', () => {
  it('requestCall callId metni ve status offered ile teklif edilen sürücüyü döndürür', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    const result = await matcher.requestCall(0, 0);
    expect(typeof result.callId).toBe('string');
    expect(result.callId.length).toBeGreaterThan(0);
    expect(result.status).toBe('offered');
    expect(result.driverId).toBe('A');
  });

  it('boş sürücü yoksa requestCall status unmatched ve driverId null döndürür', async () => {
    const { matcher } = await setup(5000);
    const result = await matcher.requestCall(0, 0);
    expect(result.status).toBe('unmatched');
    expect(result.driverId).toBeNull();
  });

  it('en yakın boş sürücü, yolcudan düz (büyük daire) mesafeye göre seçilir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0.2, 0);
    await matcher.addDriver('C', -1, 0);
    const result = await matcher.requestCall(0, 0);
    expect(result.driverId).toBe('B');
  });

  it('mesafe ham derece farkı değil büyük daire (haversine) mesafesidir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('X', 60, 0.9);
    await matcher.addDriver('Y', 60.6, 0);
    const result = await matcher.requestCall(60, 0);
    expect(result.driverId).toBe('X');
  });

  it('teklif edilen sürücü açık teklif sürerken başka çağrı almaz', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    const first = await matcher.requestCall(0, 0);
    expect(first.driverId).toBe('A');
    const second = await matcher.requestCall(0, 0);
    expect(second.status).toBe('unmatched');
    expect(second.driverId).toBeNull();
  });

  it('aynı anda gelen üç çağrıdan tek boş sürücü yalnız birine verilir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    const results = await Promise.all([
      matcher.requestCall(0, 0),
      matcher.requestCall(0, 0),
      matcher.requestCall(0, 0),
    ]);
    const offered = results.filter((r) => r.status === 'offered');
    const unmatched = results.filter((r) => r.status === 'unmatched');
    expect(offered.length).toBe(1);
    expect(offered[0]?.driverId).toBe('A');
    expect(unmatched.length).toBe(2);
  });

  it('aynı anda gelen çağrılarda iki sürücü iki farklı çağrıya verilir, üçüncü unmatched kalır', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0, 1.0);
    const results = await Promise.all([
      matcher.requestCall(0, 0),
      matcher.requestCall(0, 0),
      matcher.requestCall(0, 0),
    ]);
    const offeredIds = results
      .filter((r) => r.status === 'offered')
      .map((r) => r.driverId);
    expect(offeredIds.length).toBe(2);
    expect(new Set(offeredIds).size).toBe(2);
    expect(results.filter((r) => r.status === 'unmatched').length).toBe(1);
  });

  it('kabul edilen sürücü markFree çağrılana kadar meşgul kalır, markFree sonrası yeniden teklif alır', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    const first = await matcher.requestCall(0, 0);
    const accepted = await matcher.respond(first.callId, 'A', true);
    expect(accepted.status).toBe('accepted');
    const busy = await matcher.requestCall(0, 0);
    expect(busy.status).toBe('unmatched');
    await matcher.markFree('A');
    const again = await matcher.requestCall(0, 0);
    expect(again.status).toBe('offered');
    expect(again.driverId).toBe('A');
  });

  it('sürücü reddederse çağrı bir sonraki en yakın boş sürücüye geçer', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0, 1.0);
    const first = await matcher.requestCall(0, 0);
    expect(first.driverId).toBe('A');
    const next = await matcher.respond(first.callId, 'A', false);
    expect(next.status).toBe('offered');
    expect(next.driverId).toBe('B');
  });

  it('reddeden sürücüye aynı çağrı geri teklif edilmez; sonraki sürücü yoksa unmatched döner', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0, 1.0);
    const first = await matcher.requestCall(0, 0);
    await matcher.respond(first.callId, 'A', false);
    const last = await matcher.respond(first.callId, 'B', false);
    expect(last.status).toBe('unmatched');
    expect(last.driverId).toBeNull();
  });

  it('çağrı geçirilirken en yakın boş sürücü o anki duruma göre seçilir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0, 1.0);
    const first = await matcher.requestCall(0, 0);
    expect(first.driverId).toBe('A');
    await matcher.addDriver('D', 0, 0.7);
    const next = await matcher.respond(first.callId, 'A', false);
    expect(next.driverId).toBe('D');
  });
});

describe('kabul süresi', () => {
  it('süre içinde kabul edilmeyen teklif bir sonraki sürücüye geçer', async () => {
    const { matcher } = await setup(30);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0, 1.0);
    const first = await matcher.requestCall(0, 0);
    expect(first.driverId).toBe('A');
    await wait(80);
    const late = await matcher.respond(first.callId, 'A', true);
    expect(late.status).toBe('offered');
    expect(late.driverId).toBe('B');
  });

  it('acceptTimeoutMs içinde verilen kabul geçerlidir', async () => {
    const { matcher } = await setup(1000);
    await matcher.addDriver('A', 0, 0.5);
    const first = await matcher.requestCall(0, 0);
    const result = await matcher.respond(first.callId, 'A', true);
    expect(result.status).toBe('accepted');
    expect(result.driverId).toBe('A');
  });

  it('kısa bir beklemeden sonra uzun acceptTimeoutMs içinde verilen kabul accepted olur', async () => {
    const { matcher } = await setup(1000);
    await matcher.addDriver('A', 0, 0.5);
    const first = await matcher.requestCall(0, 0);
    await wait(50);
    const result = await matcher.respond(first.callId, 'A', true);
    expect(result.status).toBe('accepted');
    expect(result.driverId).toBe('A');
  });

  it('süre dolmuş ve başka boş sürücü yoksa geç yanıt unmatched döndürür', async () => {
    const { matcher } = await setup(20);
    await matcher.addDriver('A', 0, 0.5);
    const first = await matcher.requestCall(0, 0);
    await wait(60);
    const late = await matcher.respond(first.callId, 'A', true);
    expect(late.status).toBe('unmatched');
    expect(late.driverId).toBeNull();
  });
});

describe('yanıt hataları ve kalıcılık', () => {
  it('bilinmeyen callId için respond RangeError verir', async () => {
    const { matcher } = await setup(5000);
    const f = async () => matcher.respond('no-such-call', 'A', true);
    await expect(f()).rejects.toThrow(RangeError);
  });

  it('teklif edilmemiş sürücünün yanıtı RangeError verir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0, 1.0);
    const first = await matcher.requestCall(0, 0);
    expect(first.driverId).toBe('A');
    const f = async () => matcher.respond(first.callId, 'B', true);
    await expect(f()).rejects.toThrow(RangeError);
  });

  it('reddeden sürücünün aynı çağrıya tekrar yanıtı RangeError verir', async () => {
    const { matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    await matcher.addDriver('B', 0, 1.0);
    const first = await matcher.requestCall(0, 0);
    await matcher.respond(first.callId, 'A', false);
    const f = async () => matcher.respond(first.callId, 'A', true);
    await expect(f()).rejects.toThrow(RangeError);
  });

  it('çağrı durumu PostgreSQL de tutulur; yeni bağlantıdaki matcher aynı çağrıyı kabul ettirebilir', async () => {
    const { schema, matcher } = await setup(5000);
    await matcher.addDriver('A', 0, 0.5);
    const first = await matcher.requestCall(0, 0);
    expect(first.driverId).toBe('A');
    const pool2 = openPool(schema);
    const matcher2 = await createCallMatcher(pool2, 5000);
    const result = await matcher2.respond(first.callId, 'A', true);
    expect(result.status).toBe('accepted');
    expect(result.driverId).toBe('A');
  });
});
