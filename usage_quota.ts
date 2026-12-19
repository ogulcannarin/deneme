import pg from 'pg';

export class UnknownTenant extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'UnknownTenant';
  }
}

export interface Usage {
  allowed: boolean;
  used: number;
  remaining: number;
}

const MONTH_RE = /^\d{4}-(0[1-9]|1[0-2])$/;

function checkMonth(month: unknown): string {
  if (typeof month !== 'string' || !MONTH_RE.test(month)) {
    throw new RangeError('month must look like YYYY-MM with month 01 to 12');
  }
  return month;
}

function checkAmount(amount: unknown): number {
  if (typeof amount !== 'number' || !Number.isSafeInteger(amount) || amount < 1) {
    throw new RangeError('amount must be a whole number >= 1');
  }
  return amount;
}

function checkLimit(limit: unknown): number {
  if (typeof limit !== 'number' || !Number.isSafeInteger(limit) || limit < 0) {
    throw new RangeError('limit must be a whole number >= 0');
  }
  return limit;
}

export class UsageQuota {
  private readonly pool: pg.Pool;
  private closed = false;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 10 });
    this.pool.on('error', () => {
      // idle client errors are ignored; the next query will surface real failures
    });
  }

  private async tx<T>(fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      const result = await fn(client);
      await client.query('COMMIT');
      return result;
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    } finally {
      client.release();
    }
  }

  private async lockTenant(c: pg.PoolClient, tenant: string): Promise<void> {
    await c.query('SELECT pg_advisory_xact_lock(hashtextextended($1, 0))', ['uq:' + tenant]);
  }

  async init(): Promise<void> {
    await this.tx(async (c) => {
      await c.query('SELECT pg_advisory_xact_lock(7001)');
      await c.query(
        'CREATE TABLE IF NOT EXISTS uq_plans (' +
          'tenant text PRIMARY KEY, ' +
          'limit_value bigint NOT NULL CHECK (limit_value >= 0))',
      );
      await c.query(
        'CREATE TABLE IF NOT EXISTS uq_usage (' +
          'tenant text NOT NULL, ' +
          'month text NOT NULL, ' +
          'used bigint NOT NULL DEFAULT 0, ' +
          'PRIMARY KEY (tenant, month))',
      );
      await c.query(
        'CREATE TABLE IF NOT EXISTS uq_requests (' +
          'tenant text NOT NULL, ' +
          'request_id text NOT NULL, ' +
          'month text NOT NULL, ' +
          'amount bigint NOT NULL, ' +
          'allowed_used bigint NOT NULL, ' +
          'allowed_remaining bigint NOT NULL, ' +
          'PRIMARY KEY (tenant, request_id))',
      );
    });
  }

  async setPlan(tenant: string, limit: number): Promise<void> {
    const lim = checkLimit(limit);
    await this.tx(async (c) => {
      await this.lockTenant(c, tenant);
      await c.query(
        'INSERT INTO uq_plans (tenant, limit_value) VALUES ($1, $2) ' +
          'ON CONFLICT (tenant) DO UPDATE SET limit_value = EXCLUDED.limit_value',
        [tenant, lim],
      );
    });
  }

  async consume(tenant: string, month: string, amount: number, requestId: string): Promise<Usage> {
    checkMonth(month);
    const amt = checkAmount(amount);
    return this.tx(async (c) => {
      await this.lockTenant(c, tenant);
      const plan = await c.query('SELECT limit_value FROM uq_plans WHERE tenant = $1', [tenant]);
      if (plan.rowCount === 0) {
        throw new UnknownTenant('no plan for tenant ' + tenant);
      }
      const limit = Number(plan.rows[0].limit_value);

      const prev = await c.query(
        'SELECT allowed_used, allowed_remaining FROM uq_requests WHERE tenant = $1 AND request_id = $2',
        [tenant, requestId],
      );
      if ((prev.rowCount ?? 0) > 0) {
        return {
          allowed: true,
          used: Number(prev.rows[0].allowed_used),
          remaining: Number(prev.rows[0].allowed_remaining),
        };
      }

      await c.query(
        'INSERT INTO uq_usage (tenant, month, used) VALUES ($1, $2, 0) ON CONFLICT DO NOTHING',
        [tenant, month],
      );
      const u = await c.query(
        'SELECT used FROM uq_usage WHERE tenant = $1 AND month = $2 FOR UPDATE',
        [tenant, month],
      );
      const cur = Number(u.rows[0].used);

      if (cur + amt <= limit) {
        const newUsed = cur + amt;
        const remaining = Math.max(0, limit - newUsed);
        await c.query(
          'UPDATE uq_usage SET used = $3 WHERE tenant = $1 AND month = $2',
          [tenant, month, newUsed],
        );
        await c.query(
          'INSERT INTO uq_requests (tenant, request_id, month, amount, allowed_used, allowed_remaining) ' +
            'VALUES ($1, $2, $3, $4, $5, $6)',
          [tenant, requestId, month, amt, newUsed, remaining],
        );
        return { allowed: true, used: newUsed, remaining };
      }

      return { allowed: false, used: cur, remaining: Math.max(0, limit - cur) };
    });
  }

  async refund(tenant: string, requestId: string): Promise<boolean> {
    return this.tx(async (c) => {
      await this.lockTenant(c, tenant);
      const del = await c.query(
        'DELETE FROM uq_requests WHERE tenant = $1 AND request_id = $2 RETURNING month, amount',
        [tenant, requestId],
      );
      if ((del.rowCount ?? 0) === 0) {
        return false;
      }
      const row = del.rows[0];
      await c.query(
        'UPDATE uq_usage SET used = used - $3 WHERE tenant = $1 AND month = $2',
        [tenant, row.month, Number(row.amount)],
      );
      return true;
    });
  }

  async usage(tenant: string, month: string): Promise<{ used: number; remaining: number }> {
    checkMonth(month);
    const plan = await this.pool.query('SELECT limit_value FROM uq_plans WHERE tenant = $1', [tenant]);
    if (plan.rowCount === 0) {
      throw new UnknownTenant('no plan for tenant ' + tenant);
    }
    const limit = Number(plan.rows[0].limit_value);
    const u = await this.pool.query(
      'SELECT used FROM uq_usage WHERE tenant = $1 AND month = $2',
      [tenant, month],
    );
    const used = (u.rowCount ?? 0) > 0 ? Number(u.rows[0].used) : 0;
    return { used, remaining: Math.max(0, limit - used) };
  }

  async top(month: string, n: number): Promise<{ tenant: string; used: number }[]> {
    checkMonth(month);
    if (typeof n !== 'number' || !Number.isSafeInteger(n) || n < 0) {
      throw new RangeError('n must be a whole number >= 0');
    }
    const r = await this.pool.query(
      'SELECT tenant, used FROM uq_usage WHERE month = $1 AND used > 0',
      [month],
    );
    const rows = r.rows.map((row: any) => ({ tenant: String(row.tenant), used: Number(row.used) }));
    rows.sort((a, b) => {
      if (a.used !== b.used) return b.used - a.used;
      return a.tenant < b.tenant ? -1 : a.tenant > b.tenant ? 1 : 0;
    });
    return rows.slice(0, n);
  }

  async close(): Promise<void> {
    if (this.closed) return;
    this.closed = true;
    await this.pool.end();
  }
}
