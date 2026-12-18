// @ts-ignore
import amqp from 'amqplib';

export interface Job {
  id: string;
  payload: string;
}

type AnyObj = any;

export class JobQueue {
  private pubConn: AnyObj = null;
  private pubPromise: Promise<AnyObj> | null = null;
  private workerConn: AnyObj = null;
  private workerCh: AnyObj = null;
  private stopped = false;

  constructor(private readonly amqpUrl: string, private readonly queue: string) {}

  private publisher(): Promise<AnyObj> {
    if (this.pubPromise === null) {
      this.pubPromise = (async () => {
        const conn: AnyObj = await amqp.connect(this.amqpUrl);
        conn.on('error', () => {});
        this.pubConn = conn;
        const ch: AnyObj = await conn.createConfirmChannel();
        await ch.assertQueue(this.queue, { durable: true });
        return ch;
      })();
      this.pubPromise.catch(() => {
        this.pubPromise = null;
      });
    }
    return this.pubPromise;
  }

  async enqueue(job: Job): Promise<void> {
    if (this.stopped) {
      throw new Error('JobQueue is stopped');
    }
    const ch: AnyObj = await this.publisher();
    if (this.stopped) {
      throw new Error('JobQueue is stopped');
    }
    const body = Buffer.from(JSON.stringify({ id: job.id, payload: job.payload }), 'utf8');
    await new Promise<void>((resolve, reject) => {
      ch.sendToQueue(
        this.queue,
        body,
        { persistent: true, contentType: 'application/json' },
        (err: AnyObj) => {
          if (err) {
            reject(err);
          } else {
            resolve();
          }
        },
      );
    });
  }

  async startWorker(handler: (job: Job) => Promise<void>): Promise<void> {
    if (this.stopped) {
      throw new Error('JobQueue is stopped');
    }
    if (this.workerCh !== null) {
      throw new Error('worker already started');
    }
    const conn: AnyObj = await amqp.connect(this.amqpUrl);
    conn.on('error', () => {});
    this.workerConn = conn;
    const ch: AnyObj = await conn.createChannel();
    this.workerCh = ch;
    await ch.assertQueue(this.queue, { durable: true });
    await ch.prefetch(1);
    await ch.consume(
      this.queue,
      async (msg: AnyObj) => {
        if (msg === null) {
          return;
        }
        let job: Job;
        try {
          const data: AnyObj = JSON.parse(msg.content.toString('utf8'));
          job = { id: String(data.id), payload: String(data.payload) };
        } catch {
          try {
            ch.nack(msg, false, false);
          } catch {
            // channel already closed
          }
          return;
        }
        try {
          await handler(job);
        } catch {
          try {
            ch.nack(msg, false, true);
          } catch {
            // channel already closed; broker redelivers
          }
          return;
        }
        try {
          ch.ack(msg);
        } catch {
          // channel already closed; broker redelivers
        }
      },
      { noAck: false },
    );
  }

  async stop(): Promise<void> {
    this.stopped = true;
    const wc: AnyObj = this.workerConn;
    const pc: AnyObj = this.pubConn;
    this.workerConn = null;
    this.workerCh = null;
    this.pubConn = null;
    this.pubPromise = null;
    if (wc !== null) {
      try {
        await wc.close();
      } catch {
        // already closed
      }
    }
    if (pc !== null) {
      try {
        await pc.close();
      } catch {
        // already closed
      }
    }
  }
}
