import pg from 'pg';
import amqp from 'amqplib';

export interface Reading { id: string; sensor: string; day: string; value: number }
export interface DrainReport { stored: number; duplicates: number; rejected: number }

type AmqpConn = Awaited<ReturnType<typeof amqp.connect>>;
type SensorRange = { min: number; max: number };

function isNonEmptyString(v: unknown): v is string {
  return typeof v === 'string' && v.trim() !== '';
}

function validDay(v: unknown): v is string {
  if (typeof v !== 'string') return false;
  const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(v);
  if (!m) return false;
  const y = Number(m[1]);
  const mo = Number(m[2]);
  const d = Number(m[3]);
  if (mo < 1 || mo > 12 || d < 1) return false;
  // day 0 of the next month index gives the last day of month mo (1-based)
  const lastDay = new Date(Date.UTC(y, mo, 0)).getUTCDate();
  return d <= lastDay;
}

function parseReading(content: Buffer): Reading | null {
  let obj: unknown;
  try {
    obj = JSON.parse(content.toString('utf8'));
  } catch {
    return null;
  }
  if (typeof obj !== 'object' || obj === null || Array.isArray(obj)) return null;
  const r = obj as Record<string, unknown>;
  if (!isNonEmptyString(r.id) || !isNonEmptyString(r.sensor)) return null;
  if (!validDay(r.day)) return null;
  if (typeof r.value !== 'number' || !Number.isFinite(r.value)) return null;
  return { id: r.id, sensor: r.sensor, day: r.day, value: r.value };
}

export class SensorIngest {
  private readonly pool: pg.Pool;
  private conn: AmqpConn | null = null;
  private connecting: Promise<AmqpConn> | null = null;

  constructor(private readonly databaseUrl: string, private readonly amqpUrl: string, private readonly queue: string) {
    this.pool = new pg.Pool({ connectionString: this.databaseUrl, max: 4 });
  }

  private rejectedQueue(): string {
    return `${this.queue}.rejected`;
  }

  private async connection(): Promise<AmqpConn> {
    if (this.conn) return this.conn;
    if (!this.connecting) {
      this.connecting = amqp.connect(this.amqpUrl).then(
        (c) => {
          this.conn = c;
          this.connecting = null;
          return c;
        },
        (e: unknown) => {
          this.connecting = null;
          throw e;
        },
      );
    }
    return this.connecting;
  }

  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock(hashtext($1))', ['sensor_ingest_init']);
      await client.query(
        'CREATE TABLE IF NOT EXISTS sensor_readings (queue text NOT NULL, id text NOT NULL, sensor text NOT NULL, day text NOT NULL, value double precision NOT NULL, PRIMARY KEY (queue, id))',
      );
      await client.query(
        'CREATE TABLE IF NOT EXISTS sensor_ranges (queue text NOT NULL, sensor text NOT NULL, min double precision NOT NULL, max double precision NOT NULL, PRIMARY KEY (queue, sensor))',
      );
      await client.query('COMMIT');
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    } finally {
      client.release();
    }

    const conn = await this.connection();
    const ch = await conn.createChannel();
    try {
      await ch.assertQueue(this.queue, { durable: true });
      await ch.assertQueue(this.rejectedQueue(), { durable: true });
    } finally {
      await ch.close();
    }
  }

  async setRange(sensor: string, min: number, max: number): Promise<void> {
    if (!(min <= max)) throw new RangeError('min must not be greater than max');
    await this.pool.query(
      'INSERT INTO sensor_ranges (queue, sensor, min, max) VALUES ($1, $2, $3, $4) ON CONFLICT (queue, sensor) DO UPDATE SET min = EXCLUDED.min, max = EXCLUDED.max',
      [this.queue, sensor, min, max],
    );
  }

  private async loadRanges(): Promise<Map<string, SensorRange>> {
    const res = await this.pool.query<{ sensor: string; min: number; max: number }>(
      'SELECT sensor, min, max FROM sensor_ranges WHERE queue = $1',
      [this.queue],
    );
    const map = new Map<string, SensorRange>();
    for (const row of res.rows) {
      map.set(row.sensor, { min: Number(row.min), max: Number(row.max) });
    }
    return map;
  }

  private async store(r: Reading): Promise<boolean> {
    const res = await this.pool.query(
      'INSERT INTO sensor_readings (queue, id, sensor, day, value) VALUES ($1, $2, $3, $4, $5) ON CONFLICT (queue, id) DO NOTHING',
      [this.queue, r.id, r.sensor, r.day, r.value],
    );
    return res.rowCount === 1;
  }

  async drain(): Promise<DrainReport> {
    const report: DrainReport = { stored: 0, duplicates: 0, rejected: 0 };
    const conn = await this.connection();
    const ch = await conn.createConfirmChannel();
    try {
      const ranges = await this.loadRanges();
      const info = await ch.checkQueue(this.queue);
      let remaining = info.messageCount;
      while (remaining > 0) {
        remaining--;
        const msg = await ch.get(this.queue, { noAck: false });
        if (msg === false) break;
        const reading = parseReading(msg.content);
        let reject = reading === null;
        if (reading !== null) {
          const range = ranges.get(reading.sensor);
          if (range && (reading.value < range.min || reading.value > range.max)) reject = true;
        }
        if (reading === null || reject) {
          ch.sendToQueue(this.rejectedQueue(), msg.content, { persistent: true });
          await ch.waitForConfirms();
          ch.ack(msg);
          report.rejected++;
          continue;
        }
        const inserted = await this.store(reading);
        ch.ack(msg);
        if (inserted) report.stored++;
        else report.duplicates++;
      }
    } finally {
      await ch.close();
    }
    return report;
  }

  async daily(sensor: string, day: string): Promise<{ count: number; min: number; max: number; avg: number } | null> {
    const res = await this.pool.query<{ count: string; min: number | null; max: number | null; avg: number | null }>(
      'SELECT count(*)::text AS count, min(value) AS min, max(value) AS max, avg(value)::float8 AS avg FROM sensor_readings WHERE queue = $1 AND sensor = $2 AND day = $3',
      [this.queue, sensor, day],
    );
    const row = res.rows[0];
    if (!row || Number(row.count) === 0) return null;
    return {
      count: Number(row.count),
      min: Number(row.min),
      max: Number(row.max),
      avg: Number(row.avg),
    };
  }

  async days(sensor: string): Promise<string[]> {
    const res = await this.pool.query<{ day: string }>(
      'SELECT DISTINCT day FROM sensor_readings WHERE queue = $1 AND sensor = $2 ORDER BY day ASC',
      [this.queue, sensor],
    );
    return res.rows.map((r) => r.day);
  }

  async close(): Promise<void> {
    if (this.connecting) {
      try {
        await this.connecting;
      } catch {
        // connection failed; nothing to close
      }
    }
    if (this.conn) {
      const c = this.conn;
      this.conn = null;
      await c.close();
    }
    await this.pool.end();
  }
}
