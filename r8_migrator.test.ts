import { describe, it, expect } from 'vitest';
import pg from 'pg';
import { DATABASE_URL } from './sandbox_services';
import { migrate } from './r8_migrator';

type Mig = { id: string; sql: string };

let counter = 0;
function uid(): string {
  counter += 1;
  return 'mig' + counter;
}

function createSql(id: string): string {
  return 'CREATE TABLE ' + id + ' (x int)';
}

async function withClient<T>(fn: (c: pg.Client) => Promise<T>): Promise<T> {
  const c = new pg.Client({ connectionString: DATABASE_URL });
  await c.connect();
  try {
    return await fn(c);
  } finally {
    await c.end();
  }
}

async function recordedOf(ids: string[]): Promise<string[]> {
  return withClient(async (c) => {
    const r = await c.query('SELECT id FROM schema_migrations WHERE id = ANY($1::text[]) ORDER BY id', [ids]);
    return r.rows.map((row) => row.id as string);
  });
}

async function tableExists(name: string): Promise<boolean> {
  return withClient(async (c) => {
    const r = await c.query('SELECT to_regclass($1) AS t', [name]);
    return r.rows[0].t !== null;
  });
}

async function countRows(table: string): Promise<number> {
  return withClient(async (c) => {
    const r = await c.query('SELECT count(*)::int AS n FROM ' + table);
    return r.rows[0].n as number;
  });
}

async function errorOf(p: Promise<unknown>): Promise<unknown> {
  try {
    await p;
  } catch (e) {
    return e;
  }
  throw new Error('expected rejection');
}

describe('migrate', () => {
  it('migrate, uygulanan göçlerin id\'lerini uygulama sırasıyla döndürür', async () => {
    const a = uid();
    const b = uid();
    const result = await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }, { id: b, sql: createSql(b) }]);
    expect(result).toEqual([a, b]);
  });

  it('göçler dizideki sırayla uygulanır: sonraki göç öncekinin oluşturduğu tabloyu kullanabilir', async () => {
    const t = uid();
    const ins = uid();
    await migrate(DATABASE_URL, [
      { id: t, sql: createSql(t) },
      { id: ins, sql: 'INSERT INTO ' + t + ' (x) VALUES (1)' },
    ]);
    expect(await countRows(t)).toBe(1);
  });

  it('uygulanan her göçün id\'si schema_migrations tablosunun id sütununa kaydedilir', async () => {
    const a = uid();
    const b = uid();
    await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }, { id: b, sql: createSql(b) }]);
    expect(await recordedOf([a, b])).toEqual([a, b]);
  });

  it('schema_migrations tablosu yoksa migrate onu id sütunuyla oluşturur', async () => {
    const a = uid();
    await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }]);
    expect(await tableExists('schema_migrations')).toBe(true);
    const ok = await withClient(async (c) => {
      const r = await c.query('SELECT id FROM schema_migrations WHERE id = $1', [a]);
      return r.rows.length;
    });
    expect(ok).toBe(1);
  });

  it('daha önce kaydedilmiş bir id tekrar uygulanmaz', async () => {
    const a = uid();
    const b = uid();
    await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }]);
    const second = await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }, { id: b, sql: createSql(b) }]);
    expect(second).toEqual([b]);
  });

  it('daha önce uygulanmış göçler atlanır, yalnızca yeni göç uygulanır', async () => {
    const a = uid();
    const b = uid();
    await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }]);
    const second = await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }, { id: b, sql: createSql(b) }]);
    expect(second).toEqual([b]);
    expect(await tableExists(b)).toBe(true);
  });

  it('listede yeni göç yoksa boş dizi döner', async () => {
    const a = uid();
    await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }]);
    const again = await migrate(DATABASE_URL, [{ id: a, sql: createSql(a) }]);
    expect(again).toEqual([]);
  });

  it('boş göç listesinde boş dizi döner', async () => {
    const empty: Mig[] = [];
    expect(await migrate(DATABASE_URL, empty)).toEqual([]);
  });

  it('bir göcün sql\'i birden çok ifade içerebilir ve hepsi çalıştırılır', async () => {
    const t = uid();
    const sql = createSql(t) + '; INSERT INTO ' + t + ' (x) VALUES (1); INSERT INTO ' + t + ' (x) VALUES (2);';
    await migrate(DATABASE_URL, [{ id: t, sql }]);
    expect(await countRows(t)).toBe(2);
  });

  it('başarısız göçün bütün etkisi geri alınır', async () => {
    const f = uid();
    const sql = createSql(f) + '; SELECT 1/0;';
    await errorOf(migrate(DATABASE_URL, [{ id: f, sql }]));
    expect(await tableExists(f)).toBe(false);
  });

  it('başarısız göç kaydedilmez', async () => {
    const f = uid();
    const sql = createSql(f) + '; SELECT 1/0;';
    await errorOf(migrate(DATABASE_URL, [{ id: f, sql }]));
    expect(await recordedOf([f])).toEqual([]);
  });

  it('başarısız göçten sonraki göçler uygulanmaz', async () => {
    const f = uid();
    const after = uid();
    await errorOf(migrate(DATABASE_URL, [
      { id: f, sql: 'SELECT 1/0' },
      { id: after, sql: createSql(after) },
    ]));
    expect(await tableExists(after)).toBe(false);
    expect(await recordedOf([after])).toEqual([]);
  });

  it('bir göç başarısız olursa migrate mesajında başarısız göcün id\'si geçen bir Error ile reddedilir', async () => {
    const f = uid();
    const err = await errorOf(migrate(DATABASE_URL, [{ id: f, sql: 'SELECT 1/0' }]));
    expect(err).toBeInstanceOf(Error);
    expect((err as Error).message).toContain(f);
  });

  it('aynı çağrıda başarısız göçten önce başarıyla uygulanan göçler uygulanmış kalır', async () => {
    const ok = uid();
    const f = uid();
    const after = uid();
    const err = await errorOf(migrate(DATABASE_URL, [
      { id: ok, sql: createSql(ok) },
      { id: f, sql: 'SELECT 1/0' },
      { id: after, sql: createSql(after) },
    ]));
    expect(err).toBeInstanceOf(Error);
    expect(await tableExists(ok)).toBe(true);
    expect(await recordedOf([ok])).toEqual([ok]);
    expect(await recordedOf([after])).toEqual([]);
  });

  it('eşzamanlı migrate çağrılarında her göç tam bir kez uygulanır', async () => {
    const ids = [uid(), uid(), uid()];
    const list: Mig[] = ids.map((id) => ({ id, sql: createSql(id) }));
    const results = await Promise.all([1, 2, 3, 4].map(() => migrate(DATABASE_URL, list)));
    const all = results.flat().sort();
    expect(all).toEqual([...ids].sort());
    expect(await recordedOf(ids)).toHaveLength(3);
  });

  it('eşzamanlı göçler başarısız olmadığı sürece hiçbir çağrı hata vermez', async () => {
    const a = uid();
    const b = uid();
    const c = uid();
    const lists: Mig[][] = [
      [{ id: a, sql: createSql(a) }, { id: b, sql: createSql(b) }],
      [{ id: b, sql: createSql(b) }, { id: c, sql: createSql(c) }],
      [{ id: a, sql: createSql(a) }, { id: c, sql: createSql(c) }],
    ];
    const results = await Promise.all(lists.map((l) => migrate(DATABASE_URL, l)));
    const all = results.flat().sort();
    expect(all).toEqual([a, b, c].sort());
  });
});
