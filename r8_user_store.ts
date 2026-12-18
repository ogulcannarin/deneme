// @ts-ignore
import pg from 'pg';

export interface User {
  id: number;
  email: string;
  name: string;
}

export class DuplicateEmailError extends Error {
  constructor(message?: string) {
    super(message ?? 'email already registered');
    this.name = 'DuplicateEmailError';
  }
}

const INIT_LOCK_KEY = 718234019;
const TABLE = 'r8_users';

export class UserStore {
  private readonly pool: any;

  constructor(databaseUrl: string) {
    const PoolCtor: any = (pg as any).Pool;
    this.pool = new PoolCtor({ connectionString: databaseUrl, max: 5 });
  }

  async init(): Promise<void> {
    const client: any = await this.pool.connect();
    try {
      await client.query('BEGIN');
      // Transaction-scoped advisory lock serializes concurrent initializers.
      await client.query('SELECT pg_advisory_xact_lock($1)', [INIT_LOCK_KEY]);
      await client.query(
        `CREATE TABLE IF NOT EXISTS ${TABLE} (
           id BIGSERIAL PRIMARY KEY,
           email TEXT NOT NULL,
           name TEXT NOT NULL
         )`
      );
      await client.query(
        `CREATE UNIQUE INDEX IF NOT EXISTS ${TABLE}_email_lower_idx ON ${TABLE} (lower(email))`
      );
      await client.query('COMMIT');
    } catch (err) {
      try {
        await client.query('ROLLBACK');
      } catch {
        // ignore rollback failure
      }
      throw err;
    } finally {
      client.release();
    }
  }

  async register(email: string, name: string): Promise<User> {
    const normalized = email.toLowerCase();
    try {
      const res: any = await this.pool.query(
        `INSERT INTO ${TABLE} (email, name) VALUES ($1, $2) RETURNING id, email, name`,
        [normalized, name]
      );
      const row = res.rows[0];
      return { id: Number(row.id), email: String(row.email), name: String(row.name) };
    } catch (err: any) {
      if (err && err.code === '23505') {
        throw new DuplicateEmailError();
      }
      throw err;
    }
  }

  async findByEmail(email: string): Promise<User | undefined> {
    const res: any = await this.pool.query(
      `SELECT id, email, name FROM ${TABLE} WHERE lower(email) = lower($1) LIMIT 1`,
      [email]
    );
    if (res.rows.length === 0) {
      return undefined;
    }
    const row = res.rows[0];
    return { id: Number(row.id), email: String(row.email), name: String(row.name) };
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
