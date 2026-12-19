import pg from 'pg';
import type { Pool, PoolClient } from 'pg';

export type Lease = { token: number; expiresAt: number };
export type Holder = { owner: string; token: number; expiresAt: number };

type LockRow = {
  token: number;
  owner: string | null;
  expiresAt: number | null;
  held: boolean;
};

function checkTtl(ttl: number): void {
  if (!Number.isInteger(ttl) || ttl < 1) {
    throw new RangeError('ttl must be an integer >= 1');
  }
}

const INIT_LOCK_KEY = 727411;

export class LeaseLocks {
  private readonly pool: Pool;
  private schema: Promise<void> | null = null;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl });
  }

  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock($1)', [INIT_LOCK_KEY]);
      await client.query(
        `CREATE TABLE IF NOT EXISTS lease_locks (
           name TEXT PRIMARY KEY,
           token BIGINT NOT NULL DEFAULT 0,
           owner TEXT,
           expires_at BIGINT,
           held BOOLEAN NOT NULL DEFAULT FALSE,
           value TEXT
         )`
      );
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  private ensure(): Promise<void> {
    if (this.schema === null) {
      this.schema = this.init();
    }
    return this.schema;
  }

  private async tx<T>(fn: (c: PoolClient) => Promise<T>): Promise<T> {
    await this.ensure();
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      const result = await fn(client);
      await client.query('COMMIT');
      return result;
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  private async lockRow(c: PoolClient, name: string): Promise<LockRow | null> {
    const r = await c.query(
      'SELECT token, owner, expires_at, held FROM lease_locks WHERE name = $1 FOR UPDATE',
      [name]
    );
    if (r.rows.length === 0) {
      return null;
    }
    const x = r.rows[0];
    return {
      token: Number(x.token),
      owner: x.owner === null ? null : String(x.owner),
      expiresAt: x.expires_at === null ? null : Number(x.expires_at),
      held: Boolean(x.held),
    };
  }

  async acquire(name: string, owner: string, ttl: number, now: number): Promise<Lease | null> {
    checkTtl(ttl);
    return this.tx(async (c) => {
      await c.query(
        'INSERT INTO lease_locks (name, token, held) VALUES ($1, 0, FALSE) ON CONFLICT (name) DO NOTHING',
        [name]
      );
      const row = await this.lockRow(c, name);
      if (row === null) {
        return null;
      }
      if (row.held && row.expiresAt !== null && now < row.expiresAt) {
        return null;
      }
      const token = row.token + 1;
      const expiresAt = now + ttl;
      await c.query(
        'UPDATE lease_locks SET token = $2::bigint, owner = $3, expires_at = $4::bigint, held = TRUE WHERE name = $1',
        [name, token, owner, expiresAt]
      );
      return { token, expiresAt };
    });
  }

  async renew(name: string, token: number, ttl: number, now: number): Promise<number | null> {
    checkTtl(ttl);
    return this.tx(async (c) => {
      const row = await this.lockRow(c, name);
      if (
        row === null ||
        !row.held ||
        row.token !== token ||
        row.expiresAt === null ||
        now >= row.expiresAt
      ) {
        return null;
      }
      const expiresAt = now + ttl;
      await c.query(
        'UPDATE lease_locks SET expires_at = $2::bigint WHERE name = $1',
        [name, expiresAt]
      );
      return expiresAt;
    });
  }

  async release(name: string, token: number): Promise<boolean> {
    return this.tx(async (c) => {
      const row = await this.lockRow(c, name);
      if (row === null || !row.held || row.token !== token) {
        return false;
      }
      await c.query('UPDATE lease_locks SET held = FALSE WHERE name = $1', [name]);
      return true;
    });
  }

  async holder(name: string, now: number): Promise<Holder | null> {
    await this.ensure();
    const r = await this.pool.query(
      'SELECT owner, token, expires_at, held FROM lease_locks WHERE name = $1',
      [name]
    );
    if (r.rows.length === 0) {
      return null;
    }
    const x = r.rows[0];
    if (!x.held || x.expires_at === null) {
      return null;
    }
    const expiresAt = Number(x.expires_at);
    if (now >= expiresAt) {
      return null;
    }
    return { owner: String(x.owner), token: Number(x.token), expiresAt };
  }

  async write(name: string, token: number, value: string): Promise<boolean> {
    if (!Number.isInteger(token) || token < 1) {
      return false;
    }
    await this.ensure();
    const r = await this.pool.query(
      'UPDATE lease_locks SET value = $3 WHERE name = $1 AND token = $2::bigint',
      [name, token, value]
    );
    return (r.rowCount ?? 0) > 0;
  }

  async read(name: string): Promise<string | null> {
    await this.ensure();
    const r = await this.pool.query('SELECT value FROM lease_locks WHERE name = $1', [name]);
    if (r.rows.length === 0) {
      return null;
    }
    const v = r.rows[0].value;
    return v === null || v === undefined ? null : String(v);
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
