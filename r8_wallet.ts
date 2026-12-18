import pg from 'pg';

export type TransferResult = 'ok' | 'insufficient' | 'unknown_account' | 'invalid_amount';

// PostgreSQL error codes for serialization failures and deadlocks; these are safe to retry.
const RETRYABLE_CODES = new Set<string>(['40001', '40P01']);
const MAX_ATTEMPTS = 20;

function errorCode(err: unknown): string | undefined {
  if (typeof err === 'object' && err !== null && 'code' in err) {
    const code = (err as { code?: unknown }).code;
    return typeof code === 'string' ? code : undefined;
  }
  return undefined;
}

export class Wallets {
  private readonly pool: pg.Pool;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 10 });
  }

  async init(): Promise<void> {
    await this.pool.query(
      'CREATE TABLE IF NOT EXISTS wallets (' +
        'id TEXT PRIMARY KEY, ' +
        'balance BIGINT NOT NULL CHECK (balance >= 0))'
    );
  }

  async open(id: string, balance: number): Promise<void> {
    await this.pool.query(
      'INSERT INTO wallets (id, balance) VALUES ($1, $2) ON CONFLICT (id) DO NOTHING',
      [id, balance]
    );
  }

  async balance(id: string): Promise<number | undefined> {
    const res = await this.pool.query<{ balance: string }>(
      'SELECT balance FROM wallets WHERE id = $1',
      [id]
    );
    if (res.rows.length === 0) {
      return undefined;
    }
    return Number(res.rows[0].balance);
  }

  async transfer(from: string, to: string, amount: number): Promise<TransferResult> {
    if (!Number.isSafeInteger(amount) || amount <= 0 || from === to) {
      return 'invalid_amount';
    }
    for (let attempt = 1; ; attempt++) {
      try {
        return await this.attemptTransfer(from, to, amount);
      } catch (err: unknown) {
        const code = errorCode(err);
        if (code !== undefined && RETRYABLE_CODES.has(code) && attempt < MAX_ATTEMPTS) {
          continue;
        }
        throw err;
      }
    }
  }

  private async attemptTransfer(from: string, to: string, amount: number): Promise<TransferResult> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      // Lock both rows in a consistent order (ORDER BY id) to avoid deadlocks.
      const res = await client.query<{ id: string; balance: string }>(
        'SELECT id, balance FROM wallets WHERE id IN ($1, $2) ORDER BY id FOR UPDATE',
        [from, to]
      );
      const fromRow = res.rows.find((r) => r.id === from);
      const toRow = res.rows.find((r) => r.id === to);
      if (fromRow === undefined || toRow === undefined) {
        await client.query('ROLLBACK');
        return 'unknown_account';
      }
      if (Number(fromRow.balance) < amount) {
        await client.query('ROLLBACK');
        return 'insufficient';
      }
      await client.query('UPDATE wallets SET balance = balance - $2 WHERE id = $1', [from, amount]);
      await client.query('UPDATE wallets SET balance = balance + $2 WHERE id = $1', [to, amount]);
      await client.query('COMMIT');
      return 'ok';
    } catch (err: unknown) {
      try {
        await client.query('ROLLBACK');
      } catch {
        // ignore rollback failures; the original error is more informative
      }
      throw err;
    } finally {
      client.release();
    }
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
