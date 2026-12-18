// @ts-ignore
import pg from 'pg';

export interface StoredUser {
  id: number;
  email: string;
  name: string;
}

export class DuplicateEmailError extends Error {
  constructor(message: string = 'duplicate email') {
    super(message);
    this.name = 'DuplicateEmailError';
  }
}

// Fixed key for the transaction-scoped advisory lock that serializes schema setup
// across all UserStore instances sharing one database.
const SCHEMA_LOCK_KEY = 728311;

function toUser(row: any): StoredUser {
  return {
    id: Number(row.id),
    email: String(row.email),
    name: String(row.name),
  };
}

function isUniqueViolation(err: unknown): boolean {
  return typeof err === 'object' && err !== null && (err as { code?: unknown }).code === '23505';
}

export class UserStore {
  private readonly pool: any;
  private initPromise: Promise<void> | undefined;
  private closed = false;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 4 });
    this.pool.on('error', () => undefined);
  }

  async init(): Promise<void> {
    const client: any = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock($1)', [SCHEMA_LOCK_KEY]);
      await client.query(
        'CREATE TABLE IF NOT EXISTS users (' +
          'id BIGSERIAL PRIMARY KEY, ' +
          'email TEXT NOT NULL, ' +
          'name TEXT NOT NULL)',
      );
      await client.query(
        'CREATE UNIQUE INDEX IF NOT EXISTS users_email_lower_key ON users (lower(email))',
      );
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  private ensureInit(): Promise<void> {
    if (this.initPromise === undefined) {
      const p = this.init();
      this.initPromise = p;
      p.catch(() => {
        if (this.initPromise === p) {
          this.initPromise = undefined;
        }
      });
    }
    return this.initPromise;
  }

  async register(email: string, name: string): Promise<StoredUser> {
    await this.ensureInit();
    const normalized = email.toLowerCase();
    try {
      const result: any = await this.pool.query(
        'INSERT INTO users (email, name) VALUES ($1, $2) RETURNING id, email, name',
        [normalized, name],
      );
      return toUser(result.rows[0]);
    } catch (err) {
      if (isUniqueViolation(err)) {
        throw new DuplicateEmailError(`email already registered: ${normalized}`);
      }
      throw err;
    }
  }

  async findByEmail(email: string): Promise<StoredUser | undefined> {
    await this.ensureInit();
    const result: any = await this.pool.query(
      'SELECT id, email, name FROM users WHERE email = $1',
      [email.toLowerCase()],
    );
    if (result.rows.length === 0) {
      return undefined;
    }
    return toUser(result.rows[0]);
  }

  async close(): Promise<void> {
    if (this.closed) {
      return;
    }
    this.closed = true;
    await this.pool.end();
  }
}
