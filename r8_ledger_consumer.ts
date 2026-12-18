import pg from 'pg';
import amqp from 'amqplib';

export interface Credit {
  messageId: string;
  account: string;
  amount: number;
}

type AmqpConn = Awaited<ReturnType<typeof amqp.connect>>;
type AmqpChan = Awaited<ReturnType<AmqpConn['createChannel']>>;

const BALANCES = 'ledger_balances';
const PROCESSED = 'ledger_processed';

/** Publishes one credit message as JSON to a durable queue and waits for the broker confirm. */
export async function publishCredit(amqpUrl: string, queue: string, msg: Credit): Promise<void> {
  const conn = await amqp.connect(amqpUrl);
  try {
    const ch = await conn.createConfirmChannel();
    await ch.assertQueue(queue, { durable: true });
    ch.sendToQueue(queue, Buffer.from(JSON.stringify(msg), 'utf8'), {
      persistent: true,
      contentType: 'application/json',
    });
    await ch.waitForConfirms();
    await ch.close();
  } finally {
    await conn.close();
  }
}

/** Parses and validates a message body; returns null for a corrupt message. */
function parseCredit(text: string): Credit | null {
  let data: unknown;
  try {
    data = JSON.parse(text);
  } catch {
    return null;
  }
  if (typeof data !== 'object' || data === null || Array.isArray(data)) return null;
  const r = data as Record<string, unknown>;
  const id = r['messageId'];
  const account = r['account'];
  const amount = r['amount'];
  if (typeof id !== 'string' || id.includes('\u0000')) return null;
  if (typeof account !== 'string' || account.includes('\u0000')) return null;
  if (typeof amount !== 'number' || !Number.isSafeInteger(amount) || amount <= 0) return null;
  return { messageId: id, account, amount };
}

export class LedgerConsumer {
  private readonly pool: pg.Pool;
  private readonly amqpUrl: string;
  private readonly queue: string;
  private conn: AmqpConn | null = null;
  private channel: AmqpChan | null = null;
  private consumerTag: string | null = null;
  private stopped = false;
  private closed = false;
  private inflight = new Set<Promise<void>>();

  constructor(databaseUrl: string, amqpUrl: string, queue: string) {
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 5 });
    this.pool.on('error', () => {
      // idle client errors are handled by the pool; transient failures are retried via requeue
    });
    this.amqpUrl = amqpUrl;
    this.queue = queue;
  }

  /** Creates the balance and processed-message tables if they do not exist. */
  async init(): Promise<void> {
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock(724291)');
      await client.query(
        `CREATE TABLE IF NOT EXISTS ${BALANCES} (account TEXT PRIMARY KEY, amount BIGINT NOT NULL DEFAULT 0)`,
      );
      await client.query(`CREATE TABLE IF NOT EXISTS ${PROCESSED} (message_id TEXT PRIMARY KEY)`);
      await client.query('COMMIT');
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      client.release(true);
      throw e;
    }
    client.release();
  }

  /** Starts consuming the queue (durable), one message at a time. */
  async start(): Promise<void> {
    if (this.channel !== null || this.closed) return;
    const conn = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const ch = await conn.createChannel();
    this.channel = ch;
    await ch.assertQueue(this.queue, { durable: true });
    await ch.prefetch(1);
    const res = await ch.consume(this.queue, (msg) => {
      if (msg === null) return;
      const p: Promise<void> = this.handle(ch, msg).finally(() => {
        this.inflight.delete(p);
      });
      this.inflight.add(p);
    });
    this.consumerTag = res.consumerTag;
  }

  private async handle(ch: AmqpChan, msg: amqp.ConsumeMessage): Promise<void> {
    if (this.stopped) {
      safeNack(ch, msg, true);
      return;
    }
    const credit = parseCredit(msg.content.toString('utf8'));
    if (credit === null) {
      safeAck(ch, msg);
      return;
    }
    let client: pg.PoolClient | null = null;
    try {
      client = await this.pool.connect();
      await client.query('BEGIN');
      const ins = await client.query(
        `INSERT INTO ${PROCESSED} (message_id) VALUES ($1) ON CONFLICT (message_id) DO NOTHING`,
        [credit.messageId],
      );
      if (ins.rowCount === 1) {
        await client.query(
          `INSERT INTO ${BALANCES} (account, amount) VALUES ($1, $2)
           ON CONFLICT (account) DO UPDATE SET amount = ${BALANCES}.amount + EXCLUDED.amount`,
          [credit.account, credit.amount],
        );
      }
      await client.query('COMMIT');
      client.release();
      client = null;
    } catch {
      if (client !== null) {
        await client.query('ROLLBACK').catch(() => undefined);
        client.release(true);
        client = null;
      }
      await new Promise<void>((resolve) => setTimeout(resolve, 200));
      safeNack(ch, msg, true);
      return;
    }
    safeAck(ch, msg);
  }

  /** Returns the balance of an account; unknown accounts have 0. */
  async balance(account: string): Promise<number> {
    const res = await this.pool.query(`SELECT amount FROM ${BALANCES} WHERE account = $1`, [account]);
    if (res.rows.length === 0) return 0;
    return Number(res.rows[0].amount);
  }

  /** Stops receiving new messages and waits for in-flight ones to finish. */
  async stop(): Promise<void> {
    this.stopped = true;
    const ch = this.channel;
    const tag = this.consumerTag;
    this.consumerTag = null;
    if (ch !== null && tag !== null) {
      await ch.cancel(tag).catch(() => undefined);
    }
    await Promise.allSettled(Array.from(this.inflight));
  }

  /** Stops consuming and closes the channel, the connection and the database pool. */
  async close(): Promise<void> {
    if (this.closed) return;
    await this.stop();
    this.closed = true;
    const ch = this.channel;
    const conn = this.conn;
    this.channel = null;
    this.conn = null;
    if (ch !== null) await ch.close().catch(() => undefined);
    if (conn !== null) await conn.close().catch(() => undefined);
    await this.pool.end();
  }
}

function safeAck(ch: AmqpChan, msg: amqp.ConsumeMessage): void {
  try {
    ch.ack(msg);
  } catch {
    // channel already gone; the broker will redeliver
  }
}

function safeNack(ch: AmqpChan, msg: amqp.ConsumeMessage, requeue: boolean): void {
  try {
    ch.nack(msg, false, requeue);
  } catch {
    // channel already gone; the broker will redeliver
  }
}
