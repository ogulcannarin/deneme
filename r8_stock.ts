import pg from 'pg';

const SCHEMA_LOCK_KEY = 8410731;

type ReserveLine = { sku: string; qty: number };

function isPositiveInteger(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value > 0;
}

function isNonNegativeInteger(value: unknown): value is number {
  return typeof value === 'number' && Number.isSafeInteger(value) && value >= 0;
}

export class StockStore {
  private readonly pool: pg.Pool;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 5 });
    this.pool.on('error', () => {
      // Idle client errors are ignored; affected operations report their own errors.
    });
  }

  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock($1)', [SCHEMA_LOCK_KEY]);
      await client.query(
        'CREATE TABLE IF NOT EXISTS stock (' +
          'sku text PRIMARY KEY, ' +
          'qty integer NOT NULL CHECK (qty >= 0))'
      );
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async setStock(sku: string, qty: number): Promise<void> {
    if (typeof sku !== 'string') {
      throw new TypeError('sku must be a string');
    }
    if (!isNonNegativeInteger(qty)) {
      throw new RangeError('qty must be a non-negative integer');
    }
    await this.pool.query(
      'INSERT INTO stock (sku, qty) VALUES ($1, $2) ' +
        'ON CONFLICT (sku) DO UPDATE SET qty = EXCLUDED.qty',
      [sku, qty]
    );
  }

  async getStock(sku: string): Promise<number> {
    const result = await this.pool.query(
      'SELECT qty::int AS qty FROM stock WHERE sku = $1',
      [sku]
    );
    if (result.rows.length === 0) {
      return 0;
    }
    return Number(result.rows[0].qty);
  }

  async reserve(lines: ReserveLine[]): Promise<boolean> {
    if (!Array.isArray(lines)) {
      return false;
    }

    // Validate and aggregate per SKU.
    const totals = new Map<string, number>();
    for (const line of lines) {
      if (line === null || typeof line !== 'object') {
        return false;
      }
      const sku = (line as ReserveLine).sku;
      const qty = (line as ReserveLine).qty;
      if (typeof sku !== 'string' || !isPositiveInteger(qty)) {
        return false;
      }
      totals.set(sku, (totals.get(sku) ?? 0) + qty);
      if (!Number.isSafeInteger(totals.get(sku) as number)) {
        return false;
      }
    }

    if (totals.size === 0) {
      return true;
    }

    // Lock rows in sorted SKU order to avoid deadlocks.
    const skus = Array.from(totals.keys()).sort();

    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      for (const sku of skus) {
        const need = totals.get(sku) as number;
        const res = await client.query(
          'SELECT qty::int AS qty FROM stock WHERE sku = $1 FOR UPDATE',
          [sku]
        );
        if (res.rows.length === 0 || Number(res.rows[0].qty) < need) {
          await client.query('ROLLBACK');
          return false;
        }
      }
      for (const sku of skus) {
        const need = totals.get(sku) as number;
        await client.query(
          'UPDATE stock SET qty = qty - $2 WHERE sku = $1',
          [sku, need]
        );
      }
      await client.query('COMMIT');
      return true;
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
