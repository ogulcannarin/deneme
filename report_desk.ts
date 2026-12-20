import pg from 'pg'
import amqp from 'amqplib'

export type Params = Record<string, string>;
export interface ReportState { status: 'queued' | 'done' | 'failed'; result: string | null; error: string | null }

type Conn = Awaited<ReturnType<typeof amqp.connect>>;
type Chan = Awaited<ReturnType<Conn['createConfirmChannel']>>;
type Pool = InstanceType<typeof pg.Pool>;

const TABLE = 'report_desk_reports';
const LIVE_INDEX = 'report_desk_live_idx';

interface ReportRow {
  id: string | number;
  kind: string;
  params: string;
  status: string;
}

function canonicalParams(params: Params): string {
  const keys = Object.keys(params).sort();
  const sorted: Params = {};
  for (const k of keys) {
    sorted[k] = String(params[k]);
  }
  return JSON.stringify(sorted);
}

function errorMessage(e: unknown): string {
  return e instanceof Error ? e.message : String(e);
}

function parseJobId(content: Buffer): number | null {
  try {
    const body: unknown = JSON.parse(content.toString('utf8'));
    if (typeof body !== 'object' || body === null) return null;
    const id = (body as { id?: unknown }).id;
    if (typeof id !== 'number' || !Number.isInteger(id)) return null;
    return id;
  } catch {
    return null;
  }
}

export class ReportDesk {
  private readonly databaseUrl: string;
  private readonly amqpUrl: string;
  private readonly queue: string;
  private pool: Pool | null = null;
  private conn: Conn | null = null;
  private ch: Chan | null = null;
  private opening: Promise<void> | null = null;

  constructor(databaseUrl: string, amqpUrl: string, queue: string) {
    this.databaseUrl = databaseUrl;
    this.amqpUrl = amqpUrl;
    this.queue = queue;
  }

  private async open(): Promise<void> {
    if (this.opening === null) {
      this.opening = (async () => {
        if (this.pool === null) {
          this.pool = new pg.Pool({ connectionString: this.databaseUrl });
        }
        if (this.conn === null) {
          const conn = await amqp.connect(this.amqpUrl);
          this.conn = conn;
          this.ch = await conn.createConfirmChannel();
        }
      })();
      this.opening.catch(() => {
        this.opening = null;
      });
    }
    await this.opening;
  }

  private db(): Pool {
    if (this.pool === null) throw new Error('ReportDesk is not open');
    return this.pool;
  }

  private channel(): Chan {
    if (this.ch === null) throw new Error('ReportDesk is not open');
    return this.ch;
  }

  private async ready(): Promise<void> {
    await this.open();
  }

  async init(): Promise<void> {
    await this.ready();
    const client = await this.db().connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock(7311)');
      await client.query(
        `CREATE TABLE IF NOT EXISTS ${TABLE} (
          id BIGSERIAL PRIMARY KEY,
          queue TEXT NOT NULL,
          kind TEXT NOT NULL,
          params_key TEXT NOT NULL,
          params TEXT NOT NULL,
          status TEXT NOT NULL,
          result TEXT,
          error TEXT
        )`
      );
      await client.query(
        `CREATE UNIQUE INDEX IF NOT EXISTS ${LIVE_INDEX} ON ${TABLE} (queue, kind, params_key)
         WHERE status IN ('queued', 'done')`
      );
      await client.query('COMMIT');
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    } finally {
      client.release();
    }
    await this.channel().assertQueue(this.queue, { durable: true });
  }

  async request(kind: string, params: Params): Promise<{ id: number; fresh: boolean }> {
    await this.ready();
    const db = this.db();
    const key = canonicalParams(params);
    const stored = key;
    for (let attempt = 0; attempt < 10; attempt++) {
      const ins = await db.query(
        `INSERT INTO ${TABLE} (queue, kind, params_key, params, status)
         VALUES ($1, $2, $3, $4, 'queued')
         ON CONFLICT (queue, kind, params_key) WHERE status IN ('queued', 'done') DO NOTHING
         RETURNING id`,
        [this.queue, kind, key, stored]
      );
      if (ins.rows.length > 0) {
        const id = Number(ins.rows[0].id);
        const ch = this.channel();
        ch.sendToQueue(this.queue, Buffer.from(JSON.stringify({ id })), { persistent: true });
        await ch.waitForConfirms();
        return { id, fresh: true };
      }
      const sel = await db.query(
        `SELECT id FROM ${TABLE}
         WHERE queue = $1 AND kind = $2 AND params_key = $3 AND status IN ('queued', 'done')
         ORDER BY id DESC LIMIT 1`,
        [this.queue, kind, key]
      );
      if (sel.rows.length > 0) {
        return { id: Number(sel.rows[0].id), fresh: false };
      }
    }
    throw new Error('could not create or find report');
  }

  async work(build: (kind: string, params: Params) => Promise<string>): Promise<number | null> {
    await this.ready();
    const db = this.db();
    const ch = this.channel();
    for (;;) {
      const msg = await ch.get(this.queue, { noAck: false });
      if (msg === false) return null;
      const id = parseJobId(msg.content);
      if (id === null) {
        ch.ack(msg);
        continue;
      }
      const res = await db.query<ReportRow>(
        `SELECT id, kind, params, status FROM ${TABLE} WHERE id = $1 AND queue = $2`,
        [id, this.queue]
      );
      if (res.rows.length === 0 || res.rows[0].status !== 'queued') {
        ch.ack(msg);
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
        await db.query(
          `UPDATE ${TABLE} SET status = 'done', result = $3 WHERE id = $1 AND queue = $2 AND status = 'queued'`,
          [id, this.queue, result]
        );
      } else {
        await db.query(
          `UPDATE ${TABLE} SET status = 'failed', error = $3 WHERE id = $1 AND queue = $2 AND status = 'queued'`,
          [id, this.queue, error]
        );
      }
      ch.ack(msg);
      return id;
    }
  }

  async state(id: number): Promise<ReportState | null> {
    await this.ready();
    const res = await this.db().query<{ status: 'queued' | 'done' | 'failed'; result: string | null; error: string | null }>(
      `SELECT status, result, error FROM ${TABLE} WHERE id = $1 AND queue = $2`,
      [id, this.queue]
    );
    if (res.rows.length === 0) return null;
    const r = res.rows[0];
    return {
      status: r.status,
      result: r.status === 'done' ? r.result : null,
      error: r.status === 'failed' ? r.error : null,
    };
  }

  async forget(id: number): Promise<boolean> {
    await this.ready();
    const res = await this.db().query(
      `DELETE FROM ${TABLE} WHERE id = $1 AND queue = $2 RETURNING id`,
      [id, this.queue]
    );
    return res.rows.length > 0;
  }

  async close(): Promise<void> {
    const opening = this.opening;
    if (opening !== null) {
      await opening.catch(() => undefined);
    }
    this.opening = null;
    const pool = this.pool;
    const ch = this.ch;
    const conn = this.conn;
    this.pool = null;
    this.ch = null;
    this.conn = null;
    if (pool !== null) await pool.end();
    if (ch !== null) await ch.close().catch(() => undefined);
    if (conn !== null) await conn.close();
  }
}
