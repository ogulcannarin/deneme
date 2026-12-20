import pg from 'pg';

export class UnknownDraft extends Error {
  constructor(message: string = 'unknown draft') {
    super(message);
    this.name = 'UnknownDraft';
  }
}

export interface Invoice {
  number: string;
  customer: string;
  amount: number;
  date: string;
  cancelled: boolean;
  reason: string | null;
}

function parseDate(date: string): number {
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(date);
  if (m === null) {
    throw new RangeError('date must be YYYY-MM-DD');
  }
  const y = Number(m[1]);
  const mo = Number(m[2]);
  const d = Number(m[3]);
  const dt = new Date(0);
  dt.setUTCFullYear(y, mo - 1, d);
  if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== mo - 1 || dt.getUTCDate() !== d) {
    throw new RangeError('invalid calendar date');
  }
  return y;
}

function toCount(v: unknown): number {
  return Number(v ?? 0);
}

export class InvoiceBook {
  private readonly pool: pg.Pool;

  constructor(databaseUrl: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 8 });
  }

  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock(hashtext($1))', ['invoice_book_init']);
      await client.query(
        `CREATE TABLE IF NOT EXISTS invoice_drafts (
          id BIGSERIAL PRIMARY KEY,
          series TEXT NOT NULL,
          customer TEXT NOT NULL,
          amount BIGINT NOT NULL,
          issued_number TEXT NULL
        )`
      );
      await client.query(
        `CREATE TABLE IF NOT EXISTS invoice_series_counters (
          series TEXT NOT NULL,
          year INTEGER NOT NULL,
          last_seq BIGINT NOT NULL DEFAULT 0,
          last_date TEXT NULL,
          PRIMARY KEY (series, year)
        )`
      );
      await client.query(
        `CREATE TABLE IF NOT EXISTS invoices (
          number TEXT PRIMARY KEY,
          series TEXT NOT NULL,
          year INTEGER NOT NULL,
          seq BIGINT NOT NULL,
          customer TEXT NOT NULL,
          amount BIGINT NOT NULL,
          date TEXT NOT NULL,
          cancelled BOOLEAN NOT NULL DEFAULT FALSE,
          reason TEXT NULL,
          draft_id BIGINT NOT NULL UNIQUE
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

  async draft(series: string, customer: string, amount: number): Promise<number> {
    if (typeof series !== 'string' || !/^[A-Z]{2,5}$/.test(series)) {
      throw new RangeError('series must be 2-5 uppercase letters');
    }
    if (!Number.isInteger(amount) || amount < 1) {
      throw new RangeError('amount must be a positive integer number of kuruş');
    }
    const res = await this.pool.query<{ id: string }>(
      'INSERT INTO invoice_drafts (series, customer, amount) VALUES ($1, $2, $3) RETURNING id',
      [series, customer, amount]
    );
    return Number(res.rows[0].id);
  }

  async issue(draftId: number, date: string): Promise<string> {
    const year = parseDate(date);
    if (!Number.isInteger(draftId) || draftId < 1) {
      throw new UnknownDraft('unknown draft ' + String(draftId));
    }
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      const d = await client.query<{
        series: string;
        customer: string;
        amount: string;
        issued_number: string | null;
      }>(
        'SELECT series, customer, amount, issued_number FROM invoice_drafts WHERE id = $1 FOR UPDATE',
        [draftId]
      );
      if (d.rowCount === 0) {
        throw new UnknownDraft('unknown draft ' + String(draftId));
      }
      const row = d.rows[0];
      if (row.issued_number !== null) {
        await client.query('COMMIT');
        return row.issued_number;
      }
      const series = row.series;
      await client.query(
        'INSERT INTO invoice_series_counters (series, year) VALUES ($1, $2) ON CONFLICT DO NOTHING',
        [series, year]
      );
      const c = await client.query<{ last_seq: string; last_date: string | null }>(
        'SELECT last_seq, last_date FROM invoice_series_counters WHERE series = $1 AND year = $2 FOR UPDATE',
        [series, year]
      );
      const counter = c.rows[0];
      if (counter.last_date !== null && date < counter.last_date) {
        throw new RangeError('date is before the last invoice of this series and year');
      }
      const seq = Number(counter.last_seq) + 1;
      const number = series + '-' + String(year) + '-' + String(seq).padStart(6, '0');
      await client.query(
        'UPDATE invoice_series_counters SET last_seq = $3, last_date = $4 WHERE series = $1 AND year = $2',
        [series, year, seq, date]
      );
      await client.query(
        `INSERT INTO invoices (number, series, year, seq, customer, amount, date, cancelled, reason, draft_id)
         VALUES ($1, $2, $3, $4, $5, $6, $7, FALSE, NULL, $8)`,
        [number, series, year, seq, row.customer, row.amount, date, draftId]
      );
      await client.query('UPDATE invoice_drafts SET issued_number = $2 WHERE id = $1', [draftId, number]);
      await client.query('COMMIT');
      return number;
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async discard(draftId: number): Promise<boolean> {
    if (!Number.isInteger(draftId) || draftId < 1) {
      return false;
    }
    const res = await this.pool.query(
      'DELETE FROM invoice_drafts WHERE id = $1 AND issued_number IS NULL',
      [draftId]
    );
    return (res.rowCount ?? 0) > 0;
  }

  async cancel(number: string, reason: string): Promise<boolean> {
    const res = await this.pool.query(
      'UPDATE invoices SET cancelled = TRUE, reason = $2 WHERE number = $1 AND cancelled = FALSE',
      [number, reason]
    );
    return (res.rowCount ?? 0) > 0;
  }

  async find(number: string): Promise<Invoice | null> {
    const res = await this.pool.query<{
      number: string;
      customer: string;
      amount: string;
      date: string;
      cancelled: boolean;
      reason: string | null;
    }>(
      'SELECT number, customer, amount, date, cancelled, reason FROM invoices WHERE number = $1',
      [number]
    );
    if (res.rowCount === 0) {
      return null;
    }
    const r = res.rows[0];
    return {
      number: r.number,
      customer: r.customer,
      amount: Number(r.amount),
      date: r.date,
      cancelled: r.cancelled,
      reason: r.cancelled ? r.reason : null,
    };
  }

  async totals(series: string, year: number): Promise<{ count: number; amount: number; cancelled: number }> {
    const res = await this.pool.query<{ count: string; amount: string | null; cancelled: string }>(
      `SELECT
         COUNT(*) FILTER (WHERE NOT cancelled) AS count,
         COALESCE(SUM(amount) FILTER (WHERE NOT cancelled), 0) AS amount,
         COUNT(*) FILTER (WHERE cancelled) AS cancelled
       FROM invoices WHERE series = $1 AND year = $2`,
      [series, year]
    );
    const r = res.rows[0];
    return {
      count: toCount(r.count),
      amount: toCount(r.amount),
      cancelled: toCount(r.cancelled),
    };
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
