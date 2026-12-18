import { describe, it, expect } from 'vitest';
import pg from 'pg';
import { DATABASE_URL } from './sandbox_services';
import { migrate, Migration } from './r8_migrator';

let counter = 0;
function uid(prefix: string): string {
  counter += 1;
  return `${prefix}_r8_${counter}`;
}

async function query(sql: string, params: unknown[] = []): Promise<any[]> {
  const c = new pg.Client({ connectionString: DATABASE_URL });
  await c.connect();
  try {
    const res = await c.query(sql, params);
    return res.rows;
  } finally {
    await c.end();
  }
}

async function tableExists(name: string): Promise<boolean> {
  const rows = await query('SELECT to_regclass($1) AS r', [name]);
  return rows[0].r !== null;
}

async function recordedIds(ids: string[]): Promise<string[]> {
  const rows = await query('SELECT id FROM schema_migrations WHERE id = ANY($1)', [ids]);
  return rows.map((r: { id: string }) => r.id).sort();
}

async function captureError(p: Promise<unknown>): Promise<unknown> {
  return p.then(
    () => undefined,
    (e: unknown) => e,
  );
}

describe('migrate: applying migrations', () => {
  it('applies the migrations and resolves with their ids in the given order', async () => {
    const t = uid('t');
    const a = uid('m');
    const b = uid('m');
    const migrations: Migration[] = [
      { id: a, sql: `CREATE TABLE ${t} (x int)` },
      { id: b, sql: `INSERT INTO ${t} VALUES (1)` },
    ];
    const applied = await migrate(DATABASE_URL, migrations);
    expect(applied).toEqual([a, b]);
    const rows = await query(`SELECT x FROM ${t}`);
    expect(rows.map((r) => r.x)).toEqual([1]);
  });

  it('a later migration can depend on an earlier one because the order of the array is respected', async () => {
    const t = uid('t');
    const a = uid('m');
    const b = uid('m');
    const applied = await migrate(DATABASE_URL, [
      { id: a, sql: `CREATE TABLE ${t} (x int)` },
      { id: b, sql: `INSERT INTO ${t} VALUES (7)` },
    ]);
    expect(applied).toEqual([a, b]);
    expect((await query(`SELECT x FROM ${t}`))[0].x).toBe(7);
  });

  it('creates the schema_migrations table when it does not exist', async () => {
    const a = uid('m');
    const t = uid('t');
    const applied = await migrate(DATABASE_URL, [{ id: a, sql: `CREATE TABLE ${t} (x int)` }]);
    expect(applied).toEqual([a]);
    expect(await tableExists('schema_migrations')).toBe(true);
  });

  it('records the id of each applied migration in the id column of schema_migrations', async () => {
    const a = uid('m');
    const b = uid('m');
    const t1 = uid('t');
    const t2 = uid('t');
    await migrate(DATABASE_URL, [
      { id: a, sql: `CREATE TABLE ${t1} (x int)` },
      { id: b, sql: `CREATE TABLE ${t2} (x int)` },
    ]);
    expect(await recordedIds([a, b])).toEqual([a, b].sort());
  });

  it('resolves with an empty array when the list is empty', async () => {
    expect(await migrate(DATABASE_URL, [])).toEqual([]);
  });

  it('does not apply a migration whose id is already recorded and resolves with only the new ids', async () => {
    const t = uid('t');
    const a = uid('m');
    const b = uid('m');
    const first = await migrate(DATABASE_URL, [{ id: a, sql: `CREATE TABLE ${t} (x int)` }]);
    expect(first).toEqual([a]);
    // Re-running CREATE TABLE for a would fail, so a re-application would reject.
    const second = await migrate(DATABASE_URL, [
      { id: a, sql: `CREATE TABLE ${t} (x int)` },
      { id: b, sql: `CREATE TABLE ${t}_b (x int)` },
    ]);
    expect(second).toEqual([b]);
  });

  it('resolves with an empty array when every migration in the list is already recorded', async () => {
    const t = uid('t');
    const a = uid('m');
    const migrations: Migration[] = [{ id: a, sql: `CREATE TABLE ${t} (x int)` }];
    expect(await migrate(DATABASE_URL, migrations)).toEqual([a]);
    expect(await migrate(DATABASE_URL, migrations)).toEqual([]);
  });

  it('applies every statement of a migration whose sql contains several SQL statements', async () => {
    const t1 = uid('t');
    const t2 = uid('t');
    const a = uid('m');
    const applied = await migrate(DATABASE_URL, [
      {
        id: a,
        sql: `CREATE TABLE ${t1} (x int); INSERT INTO ${t1} VALUES (1); CREATE TABLE ${t2} (y int); INSERT INTO ${t2} VALUES (2);`,
      },
    ]);
    expect(applied).toEqual([a]);
    expect((await query(`SELECT x FROM ${t1}`))[0].x).toBe(1);
    expect((await query(`SELECT y FROM ${t2}`))[0].y).toBe(2);
  });
});

describe('migrate: failing migrations', () => {
  it('rolls back all effects of a failing migration, including its earlier statements', async () => {
    const t = uid('t');
    const bad = uid('bad');
    const err = await captureError(
      migrate(DATABASE_URL, [{ id: bad, sql: `CREATE TABLE ${t} (x int); SELECT 1/0;` }]),
    );
    expect(err).toBeInstanceOf(Error);
    expect(await tableExists(t)).toBe(false);
  });

  it('does not record the id of a failing migration', async () => {
    const t = uid('t');
    const bad = uid('bad');
    await captureError(
      migrate(DATABASE_URL, [{ id: bad, sql: `CREATE TABLE ${t} (x int); SELECT 1/0;` }]),
    );
    expect(await recordedIds([bad])).toEqual([]);
  });

  it('rejects with an Error whose message contains the id of the failing migration', async () => {
    const bad = uid('bad');
    const err = await captureError(
      migrate(DATABASE_URL, [{ id: bad, sql: 'SELECT 1/0' }]),
    );
    expect(err).toBeInstanceOf(Error);
    expect((err as Error).message).toContain(bad);
  });

  it('does not apply the migrations after a failing migration', async () => {
    const t = uid('t');
    const bad = uid('bad');
    const after = uid('after');
    const err = await captureError(
      migrate(DATABASE_URL, [
        { id: bad, sql: 'SELECT 1/0' },
        { id: after, sql: `CREATE TABLE ${t} (x int)` },
      ]),
    );
    expect(err).toBeInstanceOf(Error);
    expect(await tableExists(t)).toBe(false);
    expect(await recordedIds([after])).toEqual([]);
  });

  it('keeps the migrations applied successfully earlier in the same call', async () => {
    const t = uid('t');
    const good = uid('good');
    const bad = uid('bad');
    const err = await captureError(
      migrate(DATABASE_URL, [
        { id: good, sql: `CREATE TABLE ${t} (x int)` },
        { id: bad, sql: 'SELECT 1/0' },
      ]),
    );
    expect(err).toBeInstanceOf(Error);
    expect(await tableExists(t)).toBe(true);
    expect(await recordedIds([good])).toEqual([good]);
  });
});

describe('migrate: concurrent calls', () => {
  it('applies each migration exactly once when several calls run concurrently on the same database', async () => {
    const t = uid('t');
    const a = uid('m');
    const b = uid('m');
    const migrations: Migration[] = [
      { id: a, sql: `CREATE TABLE ${t} (x int)` },
      { id: b, sql: `INSERT INTO ${t} VALUES (5)` },
    ];
    const results = await Promise.all([
      migrate(DATABASE_URL, migrations),
      migrate(DATABASE_URL, migrations),
      migrate(DATABASE_URL, migrations),
      migrate(DATABASE_URL, migrations),
    ]);
    const all = results.flat().sort();
    expect(all).toEqual([a, b].sort());
    const rows = await query(`SELECT x FROM ${t}`);
    expect(rows.map((r) => r.x)).toEqual([5]);
  });

  it('none of several concurrent calls rejects because of the concurrency', async () => {
    const t = uid('t');
    const a = uid('m');
    const migrations: Migration[] = [{ id: a, sql: `CREATE TABLE ${t} (x int)` }];
    const outcomes = await Promise.all([
      captureError(migrate(DATABASE_URL, migrations)),
      captureError(migrate(DATABASE_URL, migrations)),
      captureError(migrate(DATABASE_URL, migrations)),
    ]);
    for (const o of outcomes) {
      expect(o).toBeUndefined();
    }
    expect(await recordedIds([a])).toEqual([a]);
  });
});
