import pg from 'pg';
import amqp from 'amqplib';

export interface Credit {
  messageId: string;
  account: string;
  amount: number;
}

type Conn = Awaited<ReturnType<typeof amqp.connect>>;
type Chan = Awaited<ReturnType<Conn['createChannel']>>;
type Pool = InstanceType<typeof pg.Pool>;

export async function publishCredit(amqpUrl: string, queue: string, msg: Credit): Promise<void> {
  const conn = await amqp.connect(amqpUrl);
  try {
    const ch = await conn.createConfirmChannel();
    await ch.assertQueue(queue, { durable: true });
    ch.sendToQueue(queue, Buffer.from(JSON.stringify(msg), 'utf8'), { persistent: true });
    await ch.waitForConfirms();
    await ch.close();
  } finally {
    await conn.close();
  }
}

function parseCredit(raw: Buffer): Credit | null {
  let data: unknown;
  try {
    data = JSON.parse(raw.toString('utf8'));
  } catch {
    return null;
  }
  if (typeof data !== 'object' || data === null || Array.isArray(data)) {
    return null;
  }
  const o = data as Record<string, unknown>;
  const messageId = o['messageId'];
  const account = o['account'];
  const amount = o['amount'];
  if (typeof messageId !== 'string' || typeof account !== 'string') {
    return null;
  }
  if (typeof amount !== 'number' || !Number.isSafeInteger(amount) || amount <= 0) {
    return null;
  }
  return { messageId, account, amount };
}

export class LedgerConsumer {
  private pool: Pool | null = null;
  private conn: Conn | null = null;
  private channel: Chan | null = null;
  private consumerTag: string | null = null;
  private stopped = false;

  constructor(private databaseUrl: string, private amqpUrl: string, private queue: string) {}

  async init(): Promise<void> {
    if (this.pool === null) {
      this.pool = new pg.Pool({ connectionString: this.databaseUrl, max: 5 });
    }
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      await client.query('SELECT pg_advisory_xact_lock(7001)');
      await client.query(
        'CREATE TABLE IF NOT EXISTS ledger_balances (account TEXT PRIMARY KEY, balance BIGINT NOT NULL DEFAULT 0)',
      );
      await client.query(
        'CREATE TABLE IF NOT EXISTS ledger_messages (message_id TEXT PRIMARY KEY, account TEXT NOT NULL, amount BIGINT NOT NULL)',
      );
      await client.query('COMMIT');
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    } finally {
      client.release();
    }
  }

  async start(): Promise<void> {
    if (this.pool === null) {
      throw new Error('LedgerConsumer not initialized: call init() first');
    }
    this.stopped = false;
    const conn = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const ch = await conn.createChannel();
    this.channel = ch;
    await ch.assertQueue(this.queue, { durable: true });
    await ch.prefetch(1);
    const reply = await ch.consume(this.queue, (m) => {
      if (m === null) {
        return;
      }
      void this.onMessage(ch, m);
    });
    this.consumerTag = reply.consumerTag;
  }

  private async onMessage(ch: Chan, m: { content: Buffer }): Promise<void> {
    try {
      if (this.stopped) {
        ch.nack(m as never, false, true);
        return;
      }
      const credit = parseCredit(m.content);
      if (credit === null) {
        ch.ack(m as never);
        return;
      }
      await this.apply(credit);
      ch.ack(m as never);
    } catch {
      try {
        ch.nack(m as never, false, true);
      } catch {
        // channel already closed; the broker will redeliver
      }
    }
  }

  private async apply(c: Credit): Promise<void> {
    if (this.pool === null) {
      throw new Error('LedgerConsumer not initialized');
    }
    const client = await this.pool.connect();
    try {
      await client.query('BEGIN');
      const ins = await client.query(
        'INSERT INTO ledger_messages (message_id, account, amount) VALUES ($1, $2, $3) ON CONFLICT (message_id) DO NOTHING',
        [c.messageId, c.account, c.amount],
      );
      if (ins.rowCount === 1) {
        await client.query(
          'INSERT INTO ledger_balances (account, balance) VALUES ($1, $2) ON CONFLICT (account) DO UPDATE SET balance = ledger_balances.balance + EXCLUDED.balance',
          [c.account, c.amount],
        );
      }
      await client.query('COMMIT');
    } catch (e) {
      await client.query('ROLLBACK').catch(() => undefined);
      throw e;
    } finally {
      client.release();
    }
  }

  async balance(account: string): Promise<number> {
    if (this.pool === null) {
      throw new Error('LedgerConsumer not initialized: call init() first');
    }
    const res = await this.pool.query('SELECT balance FROM ledger_balances WHERE account = $1', [account]);
    if (res.rows.length === 0) {
      return 0;
    }
    return Number(res.rows[0].balance);
  }

  async stop(): Promise<void> {
    this.stopped = true;
    const ch = this.channel;
    const tag = this.consumerTag;
    const conn = this.conn;
    this.channel = null;
    this.consumerTag = null;
    this.conn = null;
    if (ch !== null && tag !== null) {
      try {
        await ch.cancel(tag);
      } catch {
        // already cancelled
      }
    }
    if (ch !== null) {
      try {
        await ch.close();
      } catch {
        // already closed
      }
    }
    if (conn !== null) {
      try {
        await conn.close();
      } catch {
        // already closed
      }
    }
  }

  async close(): Promise<void> {
    await this.stop();
    if (this.pool !== null) {
      const pool = this.pool;
      this.pool = null;
      await pool.end();
    }
  }
}
