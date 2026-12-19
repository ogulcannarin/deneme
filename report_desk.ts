import pg from 'pg'
import amqp from 'amqplib'

export type Params = Record<string, string>;

export interface ReportState { status: 'queued' | 'done' | 'failed'; result: string | null; error: string | null }

interface ReportRow {
  id: number;
  kind: string;
  params: string;
  status: string;
  result: string | null;
  error: string | null;
}

const INIT_LOCK_KEY = 7312001;

function dedupeKey(kind: string, params: Params): string {
  const entries: [string, string][] = Object.keys(params)
    .sort()
    .map((k): [string, string] => [k, params[k]]);
  return JSON.stringify([kind, entries]);
}

function canonicalParams(params: Params): string {
  const out: Params = {};
  for (const k of Object.keys(params).sort()) {
    out[k] = params[k];
  }
  return JSON.stringify(out);
}

function errorMessage(e: unknown): string {
  if (e instanceof Error) return e.message;
  return String(e);
}

export class ReportDesk {
  private readonly pool: pg.Pool;
  private readonly amqpUrl: string;
  private readonly queue: string;
  private conn: any = null;
  private ch: any = null;
  private initP: Promise<void> | null = null;

  constructor(databaseUrl: string, amqpUrl: string, queue: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl });
    this.amqpUrl = amqpUrl;
    this.queue = queue;
  }

  init(): Promise<void> {
    if (this.initP === null) {
      this.initP = this.doInit();
    }
    return this.initP;
  }

  private async doInit(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock($1)', [INIT_LOCK_KEY]);
      await client.query(
        `CREATE TABLE IF NOT EXISTS report_desk_reports (
           id SERIAL PRIMARY KEY,
           queue TEXT NOT NULL,
           dedupe_key TEXT NOT NULL,
           kind TEXT NOT NULL,
           params TEXT NOT NULL,
           status TEXT NOT NULL,
           result TEXT,
           error TEXT
         )`
      );
      await client.query(
        `CREATE UNIQUE INDEX IF NOT EXISTS report_desk_reports_dedupe
           ON report_desk_reports (queue, dedupe_key)
           WHERE status IN ('queued', 'done')`
      );
      await client.query('COMMIT');
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    } finally {
      client.release();
    }

    this.conn = await amqp.connect(this.amqpUrl);
    this.ch = await this.conn.createChannel();
    await this.ch.assertQueue(this.queue, { durable: true });
  }

  private ready(): Promise<void> {
    return this.init();
  }

  async request(kind: string, params: Params): Promise<{ id: number; fresh: boolean }> {
    await this.ready();
    const key = dedupeKey(kind, params);
    for (let attempt = 0; attempt < 10; attempt++) {
      const ins = await this.pool.query<{ id: number }>(
        `INSERT INTO report_desk_reports (queue, dedupe_key, kind, params, status)
         VALUES ($1, $2, $3, $4, 'queued')
         ON CONFLICT (queue, dedupe_key) WHERE status IN ('queued', 'done') DO NOTHING
         RETURNING id`,
        [this.queue, key, kind, canonicalParams(params)]
      );
      if (ins.rows.length === 1) {
        const id = Number(ins.rows[0].id);
        const body = Buffer.from(JSON.stringify({ id }));
        this.ch.sendToQueue(this.queue, body, { persistent: true });
        return { id, fresh: true };
      }
      const sel = await this.pool.query<{ id: number }>(
        `SELECT id FROM report_desk_reports
         WHERE queue = $1 AND dedupe_key = $2 AND status IN ('queued', 'done')
         LIMIT 1`,
        [this.queue, key]
      );
      if (sel.rows.length === 1) {
        return { id: Number(sel.rows[0].id), fresh: false };
      }
    }
    throw new Error('could not create or find report');
  }

  async work(build: (kind: string, params: Params) => Promise<string>): Promise<number | null> {
    await this.ready();
    for (;;) {
      const msg = await this.ch.get(this.queue, { noAck: false });
      if (msg === false || msg === null || msg === undefined) {
        return null;
      }
      let id: number | null = null;
      try {
        const parsed: unknown = JSON.parse(msg.content.toString('utf8'));
        const rawId = (parsed as { id?: unknown } | null)?.id;
        if (typeof rawId === 'number' && Number.isInteger(rawId)) {
          id = rawId;
        }
      } catch {
        id = null;
      }
      if (id === null) {
        this.ch.ack(msg);
        continue;
      }
      const res = await this.pool.query<ReportRow>(
        `SELECT id, kind, params, status, result, error FROM report_desk_reports
         WHERE id = $1 AND queue = $2 AND status = 'queued'`,
        [id, this.queue]
      );
      if (res.rows.length !== 1) {
        this.ch.ack(msg);
        continue;
      }
      const row = res.rows[0];
      const params = JSON.parse(row.params) as Params;
      let status: 'done' | 'failed';
      let result: string | null = null;
      let error: string | null = null;
      try {
        result = await build(row.kind, params);
        status = 'done';
      } catch (e) {
        status = 'failed';
        error = errorMessage(e);
      }
      if (status === 'done') {
        await this.pool.query(
          `UPDATE report_desk_reports SET status = 'done', result = $2, error = NULL
           WHERE id = $1 AND status = 'queued'`,
          [id, result]
        );
      } else {
        await this.pool.query(
          `UPDATE report_desk_reports SET status = 'failed', result = NULL, error = $2
           WHERE id = $1 AND status = 'queued'`,
          [id, error]
        );
      }
      this.ch.ack(msg);
      return id;
    }
  }

  async state(id: number): Promise<ReportState | null> {
    await this.ready();
    const res = await this.pool.query<ReportRow>(
      `SELECT id, kind, params, status, result, error FROM report_desk_reports
       WHERE id = $1 AND queue = $2`,
      [id, this.queue]
    );
    if (res.rows.length !== 1) return null;
    const row = res.rows[0];
    const status = row.status as 'queued' | 'done' | 'failed';
    return {
      status,
      result: status === 'done' ? row.result : null,
      error: status === 'failed' ? row.error : null,
    };
  }

  async forget(id: number): Promise<boolean> {
    await this.ready();
    const res = await this.pool.query(
      `DELETE FROM report_desk_reports WHERE id = $1 AND queue = $2`,
      [id, this.queue]
    );
    return (res.rowCount ?? 0) > 0;
  }

  async close(): Promise<void> {
    if (this.initP !== null) {
      await this.initP.catch(() => undefined);
    }
    if (this.ch !== null) {
      await this.ch.close().catch(() => undefined);
      this.ch = null;
    }
    if (this.conn !== null) {
      await this.conn.close().catch(() => undefined);
      this.conn = null;
    }
    await this.pool.end();
  }
}
