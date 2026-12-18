import pg from 'pg';

export interface PayResult {
  paymentId: number;
  account: string;
  amount: number;
  replayed: boolean;
}

export class IdempotencyConflictError extends Error {
  constructor(message?: string) {
    super(message ?? 'idempotency key reused with a different account or amount');
    this.name = 'IdempotencyConflictError';
  }
}

export class Payments {
  private readonly pool: pg.Pool;
  private initPromise: Promise<void> | null = null;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl });
  }

  async init(): Promise<void> {
    if (this.initPromise === null) {
      this.initPromise = this.createTable();
      this.initPromise.catch(() => {
        this.initPromise = null;
      });
    }
    await this.initPromise;
  }

  private async createTable(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      // serialize concurrent schema creation across instances
      await client.query('SELECT pg_advisory_xact_lock(724310)');
      await client.query(
        'CREATE TABLE IF NOT EXISTS payments (' +
          'id BIGSERIAL PRIMARY KEY, ' +
          'idem_key TEXT NOT NULL UNIQUE, ' +
          'account TEXT NOT NULL, ' +
          'amount DOUBLE PRECISION NOT NULL, ' +
          'created_at TIMESTAMPTZ NOT NULL DEFAULT now())',
      );
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async pay(key: string, account: string, amount: number): Promise<PayResult> {
    if (typeof key !== 'string' || key.length === 0) {
      throw new RangeError('key must be a non-empty string');
    }
    if (typeof account !== 'string' || account.length === 0) {
      throw new RangeError('account must be a non-empty string');
    }
    if (typeof amount !== 'number' || !Number.isFinite(amount) || amount <= 0) {
      throw new RangeError('amount must be a positive finite number');
    }
    await this.init();

    const inserted = await this.pool.query(
      'INSERT INTO payments (idem_key, account, amount) VALUES ($1, $2, $3) ' +
        'ON CONFLICT (idem_key) DO NOTHING RETURNING id',
      [key, account, amount],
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
      [key],
    );
    if (existing.rows.length === 0) {
      throw new Error('idempotency record vanished; retry the payment');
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
    await this.init();
    const result = await this.pool.query(
      'SELECT COUNT(*)::int AS n FROM payments WHERE account = $1',
      [account],
    );
    return Number(result.rows[0].n);
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
