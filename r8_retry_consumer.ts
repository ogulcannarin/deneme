// @ts-ignore
import amqp from 'amqplib';

const ATTEMPTS_HEADER = 'x-attempts';
const STOP_WAIT_MS = 1500;

/**
 * Publishes a persistent message to a durable queue and resolves after the broker confirms it.
 */
export async function publish(amqpUrl: string, queue: string, body: string): Promise<void> {
  const conn: any = await amqp.connect(amqpUrl);
  try {
    const ch: any = await conn.createConfirmChannel();
    await ch.assertQueue(queue, { durable: true });
    ch.sendToQueue(queue, Buffer.from(body, 'utf8'), { persistent: true });
    await ch.waitForConfirms();
    await ch.close();
  } finally {
    await conn.close();
  }
}

export class RetryingConsumer {
  private readonly amqpUrl: string;
  private readonly queue: string;
  private readonly failedQueue: string;
  private readonly maxAttempts: number;
  private conn: any = null;
  private ch: any = null;
  private consumerTag: string | null = null;
  private stopping = false;
  private chain: Promise<void> = Promise.resolve();

  constructor(amqpUrl: string, queue: string, maxAttempts: number) {
    if (!Number.isInteger(maxAttempts) || maxAttempts < 1) {
      throw new RangeError('maxAttempts must be a positive integer');
    }
    this.amqpUrl = amqpUrl;
    this.queue = queue;
    this.failedQueue = `${queue}.failed`;
    this.maxAttempts = maxAttempts;
  }

  async start(handler: (body: string) => Promise<void>): Promise<void> {
    if (this.ch !== null) {
      throw new Error('consumer already started');
    }
    this.stopping = false;
    const conn: any = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const ch: any = await conn.createConfirmChannel();
    this.ch = ch;
    await ch.assertQueue(this.queue, { durable: true });
    await ch.assertQueue(this.failedQueue, { durable: true });
    await ch.prefetch(1);
    const res: any = await ch.consume(
      this.queue,
      (msg: any) => {
        if (msg === null) {
          return;
        }
        this.chain = this.chain
          .then(() => this.process(ch, msg, handler))
          .catch(() => undefined);
      },
      { noAck: false },
    );
    this.consumerTag = res.consumerTag;
  }

  private async process(
    ch: any,
    msg: any,
    handler: (body: string) => Promise<void>,
  ): Promise<void> {
    try {
      const headers: Record<string, unknown> = msg.properties.headers ?? {};
      const raw = headers[ATTEMPTS_HEADER];
      const prev = typeof raw === 'number' ? raw : 0;
      const body: string = msg.content.toString('utf8');

      let ok = true;
      try {
        await handler(body);
      } catch {
        ok = false;
      }

      if (ok) {
        ch.ack(msg);
        return;
      }

      const attempts = prev + 1;
      if (attempts >= this.maxAttempts) {
        await this.send(ch, this.failedQueue, body, {});
      } else {
        await this.send(ch, this.queue, body, { [ATTEMPTS_HEADER]: attempts });
      }
      ch.ack(msg);
    } catch {
      try {
        ch.nack(msg, false, true);
      } catch {
        // channel already gone; broker will redeliver unacked message
      }
    }
  }

  private async send(
    ch: any,
    queue: string,
    body: string,
    headers: Record<string, unknown>,
  ): Promise<void> {
    ch.sendToQueue(queue, Buffer.from(body, 'utf8'), { persistent: true, headers });
    await ch.waitForConfirms();
  }

  /**
   * Waits for the in-flight processing chain, but never longer than STOP_WAIT_MS.
   * If a handler is still running after that, the channel is closed anyway; the
   * broker then requeues the unacked message with its attempt header intact.
   */
  private waitChain(ms: number): Promise<void> {
    return new Promise<void>((resolve) => {
      const timer = setTimeout(() => resolve(), ms);
      this.chain.then(
        () => {
          clearTimeout(timer);
          resolve();
        },
        () => {
          clearTimeout(timer);
          resolve();
        },
      );
    });
  }

  async stop(): Promise<void> {
    this.stopping = true;
    if (this.ch !== null && this.consumerTag !== null) {
      try {
        await this.ch.cancel(this.consumerTag);
      } catch {
        // already cancelled
      }
    }
    this.consumerTag = null;
    await this.waitChain(STOP_WAIT_MS);
    if (this.ch !== null) {
      try {
        await this.ch.close();
      } catch {
        // already closed
      }
    }
    if (this.conn !== null) {
      try {
        await this.conn.close();
      } catch {
        // already closed
      }
    }
    this.ch = null;
    this.conn = null;
  }
}
