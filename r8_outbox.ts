import pg from 'pg';
import amqp from 'amqplib';

export class OrderOutbox {
  private readonly databaseUrl: string;
  private readonly amqpUrl: string;
  private readonly queue: string;
  private pool: any = null;

  constructor(databaseUrl: string, amqpUrl: string, queue: string) {
    this.databaseUrl = databaseUrl;
    this.amqpUrl = amqpUrl;
    this.queue = queue;
  }

  private db(): any {
    if (this.pool === null) {
      this.pool = new pg.Pool({ connectionString: this.databaseUrl });
    }
    return this.pool;
  }

  async init(): Promise<void> {
    const pool = this.db();
    await pool.query(
      'CREATE TABLE IF NOT EXISTS orders (' +
        'id BIGSERIAL PRIMARY KEY, ' +
        'customer TEXT NOT NULL, ' +
        'total BIGINT NOT NULL)'
    );
    await pool.query(
      'CREATE TABLE IF NOT EXISTS events (' +
        'id BIGSERIAL PRIMARY KEY, ' +
        'order_id BIGINT NOT NULL REFERENCES orders(id), ' +
        'payload TEXT NOT NULL, ' +
        'published BOOLEAN NOT NULL DEFAULT FALSE)'
    );
  }

  async placeOrder(customer: string, total: number): Promise<number> {
    if (typeof total !== 'number' || !Number.isInteger(total) || total <= 0) {
      throw new RangeError('total must be a positive integer');
    }
    const pool = this.db();
    const client: any = await pool.connect();
    try {
      await client.query('BEGIN');
      const res: any = await client.query(
        'INSERT INTO orders (customer, total) VALUES ($1, $2) RETURNING id',
        [customer, total]
      );
      const orderId = Number(res.rows[0].id);
      const payload = JSON.stringify({
        type: 'order.placed',
        orderId: orderId,
        customer: customer,
        total: total,
      });
      await client.query(
        'INSERT INTO events (order_id, payload, published) VALUES ($1, $2, FALSE)',
        [orderId, payload]
      );
      await client.query('COMMIT');
      return orderId;
    } catch (err) {
      try {
        await client.query('ROLLBACK');
      } catch (_ignored) {
        // ignore rollback failure; original error is rethrown
      }
      throw err;
    } finally {
      client.release();
    }
  }

  async pendingCount(): Promise<number> {
    const res: any = await this.db().query(
      'SELECT COUNT(*) AS n FROM events WHERE published = FALSE'
    );
    return Number(res.rows[0].n);
  }

  async relayOnce(): Promise<number> {
    const pool = this.db();
    const pending: any = await pool.query(
      'SELECT id, payload FROM events WHERE published = FALSE ORDER BY id'
    );
    if (pending.rows.length === 0) {
      return 0;
    }
    const conn: any = await amqp.connect(this.amqpUrl);
    let ch: any = null;
    let published = 0;
    try {
      ch = await conn.createConfirmChannel();
      await ch.assertQueue(this.queue, { durable: true });
      for (const row of pending.rows) {
        ch.sendToQueue(this.queue, Buffer.from(String(row.payload)), {
          persistent: true,
          contentType: 'application/json',
        });
        await ch.waitForConfirms();
        await pool.query('UPDATE events SET published = TRUE WHERE id = $1', [row.id]);
        published += 1;
      }
    } finally {
      if (ch !== null) {
        try {
          await ch.close();
        } catch (_ignored) {
          // ignore close errors
        }
      }
      try {
        await conn.close();
      } catch (_ignored) {
        // ignore close errors
      }
    }
    return published;
  }

  async close(): Promise<void> {
    if (this.pool !== null) {
      const pool = this.pool;
      this.pool = null;
      await pool.end();
    }
  }
}
