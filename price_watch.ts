import pg from 'pg';
import type { PoolClient } from 'pg';
import amqp from 'amqplib';
import type { ConfirmChannel } from 'amqplib';

export interface Watcher {
  customer: string;
  target: number;
}

interface PriceMessage {
  product: string;
  price: number;
  seq: number;
}

type AmqpConnection = Awaited<ReturnType<typeof amqp.connect>>;

const LOCK_KEY = 7311;

// Plain code-unit comparison (uppercase sorts before lowercase).
function plainCompare(a: string, b: string): number {
  if (a < b) return -1;
  if (a > b) return 1;
  return 0;
}

// Validates a raw queue message through the rules. Returns null when the message must be discarded.
function parseMessage(raw: Buffer): PriceMessage | null {
  let data: unknown;
  try {
    data = JSON.parse(raw.toString('utf8'));
  } catch {
    return null;
  }
  if (typeof data !== 'object' || data === null) return null;
  const o = data as Record<string, unknown>;
  const product = o.product;
  const price = o.price;
  const seq = o.seq;
  if (typeof product !== 'string') return null;
  if (typeof price !== 'number' || !Number.isInteger(price) || price < 0) return null;
  if (typeof seq !== 'number' || !Number.isInteger(seq) || seq < 1) return null;
  return { product, price, seq };
}

export class PriceWatch {
  private readonly pool: pg.Pool;
  private readonly amqpUrl: string;
  private readonly shop: string;
  private readonly queueName: string;
  private readonly exchangeName: string;
  private conn: AmqpConnection | null = null;

  constructor(databaseUrl: string, amqpUrl: string, shop: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl });
    this.amqpUrl = amqpUrl;
    this.shop = shop;
    this.queueName = `prices.${shop}`;
    this.exchangeName = `alerts.${shop}`;
  }

  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock($1)', [LOCK_KEY]);
      await client.query(
        'CREATE TABLE IF NOT EXISTS price_watch_requests (' +
          'shop text NOT NULL, customer text NOT NULL, product text NOT NULL, ' +
          'target double precision NOT NULL, PRIMARY KEY (shop, customer, product))',
      );
      await client.query(
        'CREATE TABLE IF NOT EXISTS price_watch_state (' +
          'shop text NOT NULL, product text NOT NULL, last_price double precision, ' +
          'last_seq double precision NOT NULL DEFAULT 0, PRIMARY KEY (shop, product))',
      );
      await client.query('COMMIT');
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    } finally {
      client.release();
    }

    const conn: AmqpConnection = this.conn ?? (await amqp.connect(this.amqpUrl));
    this.conn = conn;
    const ch = await conn.createChannel();
    ch.on('error', () => undefined);
    try {
      await ch.assertQueue(this.queueName, { durable: true });
      await ch.assertExchange(this.exchangeName, 'fanout', { durable: true });
    } finally {
      await ch.close().catch(() => undefined);
    }
  }

  async watch(customer: string, product: string, target: number): Promise<void> {
    if (typeof target !== 'number' || !Number.isInteger(target) || target < 1) {
      throw new RangeError(`target must be an integer of 1 or more, got ${String(target)}`);
    }
    await this.pool.query(
      'INSERT INTO price_watch_requests (shop, customer, product, target) VALUES ($1, $2, $3, $4) ' +
        'ON CONFLICT (shop, customer, product) DO UPDATE SET target = EXCLUDED.target',
      [this.shop, customer, product, target],
    );
  }

  async unwatch(customer: string, product: string): Promise<boolean> {
    const res = await this.pool.query(
      'DELETE FROM price_watch_requests WHERE shop = $1 AND customer = $2 AND product = $3',
      [this.shop, customer, product],
    );
    return (res.rowCount ?? 0) > 0;
  }

  async watchers(product: string): Promise<Watcher[]> {
    const res = await this.pool.query<{ customer: string; target: number }>(
      'SELECT customer, target FROM price_watch_requests WHERE shop = $1 AND product = $2',
      [this.shop, product],
    );
    const list: Watcher[] = res.rows.map((r) => ({ customer: r.customer, target: Number(r.target) }));
    list.sort((a, b) => plainCompare(a.customer, b.customer));
    return list;
  }

  async lastPrice(product: string): Promise<number | null> {
    const res = await this.pool.query<{ last_price: number | null }>(
      'SELECT last_price FROM price_watch_state WHERE shop = $1 AND product = $2',
      [this.shop, product],
    );
    if (res.rows.length === 0) return null;
    const v = res.rows[0].last_price;
    return v === null || v === undefined ? null : Number(v);
  }

  async process(): Promise<number> {
    const conn = this.conn;
    if (conn === null) {
      throw new Error('PriceWatch.init() must be called first');
    }
    const ch: ConfirmChannel = await conn.createConfirmChannel();
    ch.on('error', () => undefined);
    const client = await this.pool.connect();
    let broken = false;
    try {
      let count = 0;
      for (;;) {
        const msg = await ch.get(this.queueName, { noAck: false });
        if (msg === false) break;
        const parsed = parseMessage(msg.content);
        if (parsed !== null) {
          count += await this.applyPrice(client, ch, parsed);
        }
        ch.ack(msg);
      }
      return count;
    } catch (e) {
      broken = true;
      throw e;
    } finally {
      client.release(broken);
      await ch.close().catch(() => undefined);
    }
  }

  async close(): Promise<void> {
    if (this.conn !== null) {
      const c = this.conn;
      this.conn = null;
      await c.close().catch(() => undefined);
    }
    await this.pool.end();
  }

  private async applyPrice(client: PoolClient, ch: ConfirmChannel, p: PriceMessage): Promise<number> {
    await client.query('BEGIN');
    try {
      await client.query(
        'INSERT INTO price_watch_state (shop, product, last_price, last_seq) VALUES ($1, $2, NULL, 0) ' +
          'ON CONFLICT (shop, product) DO NOTHING',
        [this.shop, p.product],
      );
      const st = await client.query<{ last_seq: number }>(
        'SELECT last_seq FROM price_watch_state WHERE shop = $1 AND product = $2 FOR UPDATE',
        [this.shop, p.product],
      );
      const lastSeq = Number(st.rows[0].last_seq);
      if (p.seq <= lastSeq) {
        await client.query('COMMIT');
        return 0;
      }
      await client.query(
        'UPDATE price_watch_state SET last_price = $3, last_seq = $4 WHERE shop = $1 AND product = $2',
        [this.shop, p.product, p.price, p.seq],
      );
      const hits = await client.query<{ customer: string; target: number }>(
        'SELECT customer, target FROM price_watch_requests ' +
          'WHERE shop = $1 AND product = $2 AND target >= $3 FOR UPDATE',
        [this.shop, p.product, p.price],
      );
      const customers = hits.rows.map((r) => r.customer);
      customers.sort(plainCompare);
      for (const customer of customers) {
        const body = JSON.stringify({ customer, product: p.product, price: p.price });
        ch.publish(this.exchangeName, '', Buffer.from(body, 'utf8'), { persistent: true });
      }
      if (customers.length > 0) {
        await ch.waitForConfirms();
        await client.query(
          'DELETE FROM price_watch_requests WHERE shop = $1 AND product = $2 AND customer = ANY($3::text[])',
          [this.shop, p.product, customers],
        );
      }
      await client.query('COMMIT');
      return customers.length;
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    }
  }
}
