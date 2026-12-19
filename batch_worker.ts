import amqp from 'amqplib';

export interface BatchReport { batches: number; handled: number; bad: number }

type Handler = (records: string[]) => Promise<number[] | void>;

export class BatchWorker {
  private conn: amqp.ChannelModel | null = null;
  private ch: amqp.ConfirmChannel | null = null;
  private badQueue: string;

  constructor(private amqpUrl: string, private queue: string, private batchSize: number) {
    if (!Number.isInteger(batchSize) || batchSize < 1 || batchSize > 500) {
      throw new RangeError('batchSize must be a whole number from 1 to 500');
    }
    this.badQueue = queue + '.bad';
  }

  async init(): Promise<void> {
    const conn = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const ch = await conn.createConfirmChannel();
    this.ch = ch;
    await ch.assertQueue(this.queue, { durable: true });
    await ch.assertQueue(this.badQueue, { durable: true });
  }

  private channel(): amqp.ConfirmChannel {
    if (this.ch === null) {
      throw new Error('BatchWorker is not initialised');
    }
    return this.ch;
  }

  async add(record: string): Promise<void> {
    const c = this.channel();
    c.sendToQueue(this.queue, Buffer.from(record, 'utf8'), { persistent: true });
    await c.waitForConfirms();
  }

  private async runBatch(handler: Handler): Promise<{ handled: number; bad: number }> {
    const c = this.channel();
    const msgs: amqp.GetMessage[] = [];
    while (msgs.length < this.batchSize) {
      const m = await c.get(this.queue, { noAck: false });
      if (!m) break;
      msgs.push(m);
    }
    if (msgs.length === 0) {
      return { handled: 0, bad: 0 };
    }

    const records = msgs.map((m) => m.content.toString('utf8'));
    let refused: number[];
    try {
      const result = await handler(records);
      const list = result ?? [];
      for (const idx of list) {
        if (!Number.isInteger(idx) || idx < 0 || idx >= msgs.length) {
          throw new RangeError(`handler returned index ${idx} not in batch of ${msgs.length}`);
        }
      }
      refused = Array.from(new Set(list)).sort((a, b) => a - b);
    } catch (err) {
      for (const m of msgs) {
        try {
          c.nack(m, false, true);
        } catch {
          // channel already closed: the broker redelivers unacked records
        }
      }
      throw err;
    }

    for (const idx of refused) {
      c.sendToQueue(this.badQueue, msgs[idx].content, { persistent: true });
      await c.waitForConfirms();
    }
    const refusedSet = new Set(refused);
    for (let i = 0; i < msgs.length; i++) {
      c.ack(msgs[i]);
    }
    void refusedSet;
    return { handled: msgs.length, bad: refused.length };
  }

  async next(handler: Handler): Promise<number> {
    const r = await this.runBatch(handler);
    return r.handled;
  }

  async drain(handler: Handler): Promise<BatchReport> {
    const report: BatchReport = { batches: 0, handled: 0, bad: 0 };
    for (;;) {
      const r = await this.runBatch(handler);
      if (r.handled === 0) break;
      report.batches += 1;
      report.handled += r.handled;
      report.bad += r.bad;
    }
    return report;
  }

  async takeBad(): Promise<string[]> {
    const c = this.channel();
    const out: string[] = [];
    for (;;) {
      const m = await c.get(this.badQueue, { noAck: false });
      if (!m) break;
      out.push(m.content.toString('utf8'));
      c.ack(m);
    }
    return out;
  }

  async close(): Promise<void> {
    const ch = this.ch;
    const conn = this.conn;
    this.ch = null;
    this.conn = null;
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
}
