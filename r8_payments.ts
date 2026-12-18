// @ts-ignore
import pg from 'pg';

// Payments are stored in PostgreSQL. The idempotency key is global and is
// enforced by a UNIQUE column. A single INSERT ... ON CONFLICT DO NOTHING
// decides who wins a race: exactly one request inserts the row and gets
// replayed=false; every other request finds the committed row and compares
// account and amount with it.

export class IdempotencyConflictError extends Error {
  constructor(message?: string) {
    super(message ?? 'idempotency key already used with a different account or amount');
    this.name = 'IdempotencyConflictError';
  }
}

export interface PayResult {
  paymentId: number;
  account: string;
  amount: number;
  replayed: boolean;
}

// The pg module is loaded at runtime; its types are used loosely here.
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type AnyPool = any;

export class Payments {
  private readonly pool: AnyPool;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 5 });
  }

  async init(): Promise<void> {
    await this.pool.query(
      'CREATE TABLE IF NOT EXISTS payments (' +
        'id BIGSERIAL PRIMARY KEY, ' +
        'idem_key TEXT NOT NULL UNIQUE, ' +
        'account TEXT NOT NULL, ' +
        'amount DOUBLE PRECISION NOT NULL, ' +
        'created_at TIMESTAMPTZ NOT NULL DEFAULT now())'
    );
    await this.pool.query('CREATE INDEX IF NOT EXISTS payments_account_idx ON payments (account)');
  }

  async pay(key: string, account: string, amount: number): Promise<PayResult> {
    const inserted = await this.pool.query(
      'INSERT INTO payments (idem_key, account, amount) VALUES ($1, $2, $3) ' +
        'ON CONFLICT (idem_key) DO NOTHING RETURNING id',
      [key, account, amount]
    );
    if (inserted.rows.length > 0) {
      return {
        paymentId: Number(inserted.rows[0].id),
        account,
        amount,
        replayed: false,
      };
    }

    const existing = await this.pool.query(
      'SELECT id, account, amount FROM payments WHERE idem_key = $1',
      [key]
    );
    if (existing.rows.length === 0) {
      // Should not happen: the conflicting row is committed before ON CONFLICT returns.
      throw new Error('idempotency record not found after conflict');
    }
    const row = existing.rows[0];
    if (row.account !== account || Number(row.amount) !== amount) {
      throw new IdempotencyConflictError();
    }
    return {
      paymentId: Number(row.id),
      account,
      amount,
      replayed: true,
    };
  }

  async count(account: string): Promise<number> {
    const res = await this.pool.query(
      'SELECT COUNT(*) AS n FROM payments WHERE account = $1',
      [account]
    );
    return Number(res.rows[0].n);
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
