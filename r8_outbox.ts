import pg from 'pg';
import amqp from 'amqplib';

export class OrderOutbox {
  private readonly pool: InstanceType<typeof pg.Pool>;
  private readonly amqpUrl: string;
  private readonly queue: string;

  constructor(databaseUrl: string, amqpUrl: string, queue: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl });
    this.amqpUrl = amqpUrl;
    this.queue = queue;
  }

  async init(): Promise<void> {
    await this.pool.query(
      'CREATE TABLE IF NOT EXISTS r8_orders (' +
        'id BIGSERIAL PRIMARY KEY, ' +
        'customer TEXT NOT NULL, ' +
        'total BIGINT NOT NULL)'
    );
    await this.pool.query(
      'CREATE TABLE IF NOT EXISTS r8_outbox_events (' +
        'id BIGSERIAL PRIMARY KEY, ' +
        'order_id BIGINT NOT NULL, ' +
        'payload TEXT NOT NULL, ' +
        'published BOOLEAN NOT NULL DEFAULT false)'
    );
  }

  async placeOrder(customer: string, total: number): Promise<number> {
    if (typeof customer !== 'string') {
      throw new TypeError('customer must be a string');
    }
    if (typeof total !== 'number' || !Number.isInteger(total) || total <= 0) {
      throw new RangeError('total must be a positive integer');
    }
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      const r = await client.query(
        'INSERT INTO r8_orders (customer, total) VALUES ($1, $2) RETURNING id',
        [customer, total]
      );
      const orderId = Number(r.rows[0].id);
      const payload = JSON.stringify({
        type: 'order.placed',
        orderId,
        customer,
        total,
      });
      await client.query(
        'INSERT INTO r8_outbox_events (order_id, payload) VALUES ($1, $2)',
        [orderId, payload]
      );
      await client.query('COMMIT');
      return orderId;
    } catch (err) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw err;
    } finally {
      client.release();
    }
  }

  async pendingCount(): Promise<number> {
    const r = await this.pool.query(
      'SELECT COUNT(*) AS n FROM r8_outbox_events WHERE published = false'
    );
    return Number(r.rows[0].n);
  }

  async relayOnce(): Promise<number> {
    const conn = await amqp.connect(this.amqpUrl);
    try {
      const ch = await conn.createConfirmChannel();
      await ch.assertQueue(this.queue, { durable: true });
      const pending = await this.pool.query(
        'SELECT id, payload FROM r8_outbox_events WHERE published = false ORDER BY id'
      );
      let count = 0;
      for (const row of pending.rows) {
        ch.sendToQueue(this.queue, Buffer.from(String(row.payload), 'utf8'), {
          persistent: true,
        });
        await ch.waitForConfirms();
        await this.pool.query(
          'UPDATE r8_outbox_events SET published = true WHERE id = $1',
          [row.id]
        );
        count++;
      }
      return count;
    } finally {
      await conn.close().catch(() => undefined);
    }
  }

  async close(): Promise<void> {
    await this.pool.end();
  }
}
