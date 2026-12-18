import pg from 'pg';

export type TransferResult = 'ok' | 'insufficient' | 'unknown_account' | 'invalid_amount';

interface BalanceRow {
  id: string;
  balance: string;
}

const INIT_LOCK_KEY = 818181;

export class Wallets {
  private readonly pool: pg.Pool;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl });
  }

  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock($1)', [INIT_LOCK_KEY]);
      await client.query(
        'CREATE TABLE IF NOT EXISTS wallets (id TEXT PRIMARY KEY, balance BIGINT NOT NULL CHECK (balance >= 0))'
      );
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async open(id: string, balance: number): Promise<void> {
    await this.pool.query('INSERT INTO wallets (id, balance) VALUES ($1, $2)', [id, balance]);
  }

  async balance(id: string): Promise<number | undefined> {
    const result = await this.pool.query<BalanceRow>('SELECT id, balance FROM wallets WHERE id = $1', [id]);
    if (result.rows.length === 0) {
      return undefined;
    }
    return Number(result.rows[0].balance);
  }

  async transfer(from: string, to: string, amount: number): Promise<TransferResult> {
    if (!Number.isSafeInteger(amount) || amount <= 0 || from === to) {
      return 'invalid_amount';
    }

    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');

      // Lock both rows one at a time in ascending id order to avoid deadlocks.
      const first = from < to ? from : to;
      const second = from < to ? to : from;

      const firstRes = await client.query<BalanceRow>(
        'SELECT id, balance FROM wallets WHERE id = $1 FOR UPDATE',
        [first]
      );
      const secondRes = await client.query<BalanceRow>(
        'SELECT id, balance FROM wallets WHERE id = $1 FOR UPDATE',
        [second]
      );

      if (firstRes.rows.length === 0 || secondRes.rows.length === 0) {
        await client.query('ROLLBACK');
        return 'unknown_account';
      }

      const fromRow = firstRes.rows[0].id === from ? firstRes.rows[0] : secondRes.rows[0];
      const fromBalance = Number(fromRow.balance);
      if (fromBalance < amount) {
        await client.query('ROLLBACK');
        return 'insufficient';
      }

      await client.query('UPDATE wallets SET balance = balance - $2 WHERE id = $1', [from, amount]);
      await client.query('UPDATE wallets SET balance = balance + $2 WHERE id = $1', [to, amount]);
      await client.query('COMMIT');
      return 'ok';
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
