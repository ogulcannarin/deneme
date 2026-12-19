import pg from 'pg';
import amqp from 'amqplib';

const TABLE = 'settings_hub_values';
const INIT_LOCK_KEY = 716203;

function randomId(): string {
  return Math.random().toString(36).slice(2) + Date.now().toString(36);
}

function parseAnnouncementKey(content: Buffer): string | undefined {
  try {
    const data = JSON.parse(content.toString('utf8'));
    if (
      data !== null &&
      typeof data === 'object' &&
      typeof data.key === 'string' &&
      data.key.length > 0 &&
      typeof data.version === 'number'
    ) {
      return data.key;
    }
  } catch {
    // malformed message: ignored
  }
  return undefined;
}

export class SettingsHub {
  private client: any = null;
  private conn: any = null;
  private ch: any = null;
  private queueName = '';
  private readonly exchange: string;
  private readonly memory = new Map<string, string>();
  private writeChain: Promise<void> = Promise.resolve();
  private initialized = false;
  private closed = false;

  constructor(
    private readonly databaseUrl: string,
    private readonly amqpUrl: string,
    private readonly app: string,
  ) {
    this.exchange = `settings.${app}`;
  }

  async init(): Promise<void> {
    if (this.initialized) return;
    const client = new pg.Client({ connectionString: this.databaseUrl });
    await client.connect();
    this.client = client;

    await client.query('BEGIN');
    try {
      await client.query('SELECT pg_advisory_xact_lock($1)', [INIT_LOCK_KEY]);
      await client.query(
        `CREATE TABLE IF NOT EXISTS ${TABLE} (
          app_name text NOT NULL,
          setting_key text NOT NULL,
          setting_value text,
          version integer NOT NULL,
          deleted boolean NOT NULL DEFAULT false,
          PRIMARY KEY (app_name, setting_key)
        )`,
      );
      await client.query('COMMIT');
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    }

    const conn = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const ch = await conn.createConfirmChannel();
    this.ch = ch;
    await ch.assertExchange(this.exchange, 'fanout', { durable: true });
    this.queueName = `settings_hub.${this.app}.${randomId()}`;
    await ch.assertQueue(this.queueName, { exclusive: true, durable: false, autoDelete: false });
    await ch.bindQueue(this.queueName, this.exchange, '');

    // Snapshot taken after the queue is bound, so no later change is missed.
    const res = await client.query(
      `SELECT setting_key, setting_value FROM ${TABLE} WHERE app_name = $1 AND NOT deleted`,
      [this.app],
    );
    for (const row of res.rows) {
      this.memory.set(row.setting_key, row.setting_value);
    }
    this.initialized = true;
  }

  get(key: string): string | undefined {
    return this.memory.get(key);
  }

  all(): Record<string, string> {
    const out: Record<string, string> = {};
    for (const [k, v] of this.memory) {
      Object.defineProperty(out, k, { value: v, enumerable: true, writable: true, configurable: true });
    }
    return out;
  }

  async set(key: string, value: string): Promise<number> {
    if (typeof key !== 'string' || key.trim() === '') {
      throw new RangeError('setting key must not be empty');
    }
    // Local memory is updated synchronously at call time.
    this.memory.set(key, value);
    return this.enqueue(async () => {
      const r = await this.client.query(
        `INSERT INTO ${TABLE} (app_name, setting_key, setting_value, version, deleted)
         VALUES ($1, $2, $3, 1, false)
         ON CONFLICT (app_name, setting_key) DO UPDATE SET
           setting_value = EXCLUDED.setting_value,
           deleted = false,
           version = ${TABLE}.version + 1
         RETURNING version`,
        [this.app, key, value],
      );
      const version: number = r.rows[0].version;
      await this.publish(key, version);
      return version;
    });
  }

  async unset(key: string): Promise<boolean> {
    if (!this.memory.has(key)) return false;
    this.memory.delete(key);
    await this.enqueue(async () => {
      const r = await this.client.query(
        `UPDATE ${TABLE} SET deleted = true, version = version + 1
         WHERE app_name = $1 AND setting_key = $2 AND NOT deleted
         RETURNING version`,
        [this.app, key],
      );
      if (r.rows.length > 0) {
        await this.publish(key, r.rows[0].version);
      }
    });
    return true;
  }

  async sync(): Promise<string[]> {
    await this.writeChain;
    const keys = new Set<string>();
    for (;;) {
      const msg = await this.ch.get(this.queueName, { noAck: true });
      if (!msg) break;
      const key = parseAnnouncementKey(msg.content);
      if (key !== undefined) keys.add(key);
    }
    if (keys.size === 0) return [];

    const list = [...keys].sort();
    const r = await this.client.query(
      `SELECT setting_key, setting_value FROM ${TABLE}
       WHERE app_name = $1 AND setting_key = ANY($2::text[]) AND NOT deleted`,
      [this.app, list],
    );
    const current = new Map<string, string>();
    for (const row of r.rows) {
      current.set(row.setting_key, row.setting_value);
    }

    const changed: string[] = [];
    for (const key of list) {
      const newVal = current.get(key);
      const oldVal = this.memory.get(key);
      if (newVal === oldVal) continue;
      if (newVal === undefined) {
        this.memory.delete(key);
      } else {
        this.memory.set(key, newVal);
      }
      changed.push(key);
    }
    return changed;
  }

  async close(): Promise<void> {
    if (this.closed) return;
    this.closed = true;
    await this.writeChain;
    if (this.ch) {
      try {
        await this.ch.deleteQueue(this.queueName);
      } catch {
        // queue may already be gone
      }
      try {
        await this.ch.close();
      } catch {
        // already closed
      }
      this.ch = null;
    }
    if (this.conn) {
      try {
        await this.conn.close();
      } catch {
        // already closed
      }
      this.conn = null;
    }
    if (this.client) {
      await this.client.end();
      this.client = null;
    }
  }

  // Serializes database writes and announcements in call order.
  private enqueue<T>(work: () => Promise<T>): Promise<T> {
    const op = this.writeChain.then(work);
    this.writeChain = op.then(
      () => undefined,
      () => undefined,
    );
    return op;
  }

  private publish(key: string, version: number): Promise<void> {
    const body = Buffer.from(JSON.stringify({ key, version }));
    return new Promise<void>((resolve, reject) => {
      this.ch.publish(
        this.exchange,
        '',
        body,
        { persistent: true, contentType: 'application/json' },
        (err: unknown) => {
          if (err) reject(err);
          else resolve();
        },
      );
    });
  }
}
