import amqp from 'amqplib';

// Attempt count is stored in the message headers and carried on every republish,
// so a restarted consumer keeps counting.
const ATTEMPTS_HEADER = 'x-attempts';

type Conn = Awaited<ReturnType<typeof amqp.connect>>;
type Ch = Awaited<ReturnType<Conn['createChannel']>>;
type ConfirmCh = Awaited<ReturnType<Conn['createConfirmChannel']>>;

// Message type from amqplib consume callback (kept loose to avoid type coupling).
// eslint-disable-next-line @typescript-eslint/no-explicit-any
type AnyMsg = any;

function attemptsOf(headers: unknown): number {
  if (headers === null || typeof headers !== 'object') {
    return 0;
  }
  const v = (headers as Record<string, unknown>)[ATTEMPTS_HEADER];
  const n = typeof v === 'number' ? v : Number(v ?? 0);
  return Number.isFinite(n) && n > 0 ? Math.floor(n) : 0;
}

function sendConfirmed(
  ch: ConfirmCh,
  queue: string,
  content: Buffer,
  attempts: number,
): Promise<void> {
  return new Promise<void>((resolve, reject) => {
    ch.sendToQueue(
      queue,
      content,
      { persistent: true, headers: { [ATTEMPTS_HEADER]: attempts } },
      (err: unknown) => {
        if (err) {
          reject(err instanceof Error ? err : new Error(String(err)));
        } else {
          resolve();
        }
      },
    );
  });
}

export async function publish(amqpUrl: string, queue: string, body: string): Promise<void> {
  const conn = await amqp.connect(amqpUrl);
  try {
    const ch = await conn.createConfirmChannel();
    await ch.assertQueue(queue, { durable: true });
    await new Promise<void>((resolve, reject) => {
      ch.sendToQueue(queue, Buffer.from(body, 'utf8'), { persistent: true }, (err: unknown) => {
        if (err) {
          reject(err instanceof Error ? err : new Error(String(err)));
        } else {
          resolve();
        }
      });
    });
    await ch.close();
  } finally {
    await conn.close();
  }
}

export class RetryingConsumer {
  private conn: Conn | null = null;
  private consumeCh: Ch | null = null;
  private pubCh: ConfirmCh | null = null;
  private consumerTag: string | null = null;
  private handler: ((body: string) => Promise<void>) | null = null;
  private stopped = false;
  private inFlight: Promise<void> = Promise.resolve();

  constructor(
    private amqpUrl: string,
    private queue: string,
    private maxAttempts: number,
  ) {}

  private get failedQueue(): string {
    return `${this.queue}.failed`;
  }

  async start(handler: (body: string) => Promise<void>): Promise<void> {
    this.handler = handler;
    this.stopped = false;
    const conn = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const consumeCh = await conn.createChannel();
    this.consumeCh = consumeCh;
    await consumeCh.assertQueue(this.queue, { durable: true });
    await consumeCh.assertQueue(this.failedQueue, { durable: true });
    await consumeCh.prefetch(1);
    const pubCh = await conn.createConfirmChannel();
    this.pubCh = pubCh;
    const res = await consumeCh.consume(
      this.queue,
      (msg: AnyMsg) => {
        if (msg === null || this.stopped) {
          return;
        }
        this.inFlight = this.inFlight.then(() => this.process(msg));
      },
      { noAck: false },
    );
    this.consumerTag = res.consumerTag;
  }

  private async process(msg: AnyMsg): Promise<void> {
    const ch = this.consumeCh;
    const pub = this.pubCh;
    const handler = this.handler;
    if (!ch || !pub || !handler) {
      return;
    }
    const made = attemptsOf(msg.properties?.headers) + 1;
    const content: Buffer = msg.content;
    let ok = true;
    try {
      await handler(content.toString('utf8'));
    } catch {
      ok = false;
    }
    try {
      if (ok) {
        ch.ack(msg);
      } else if (made >= this.maxAttempts) {
        await sendConfirmed(pub, this.failedQueue, content, made);
        ch.ack(msg);
      } else {
        await sendConfirmed(pub, this.queue, content, made);
        ch.ack(msg);
      }
    } catch {
      // Publish or ack failed (e.g. channel closed): leave the message unacked so the
      // broker redelivers it.
    }
  }

  async stop(): Promise<void> {
    this.stopped = true;
    const ch = this.consumeCh;
    const tag = this.consumerTag;
    if (ch && tag !== null) {
      try {
        await ch.cancel(tag);
      } catch {
        // ignore
      }
    }
    try {
      await this.inFlight;
    } catch {
      // ignore
    }
    if (this.pubCh) {
      try {
        await this.pubCh.close();
      } catch {
        // ignore
      }
      this.pubCh = null;
    }
    if (ch) {
      try {
        await ch.close();
      } catch {
        // ignore
      }
      this.consumeCh = null;
    }
    this.consumerTag = null;
    if (this.conn) {
      try {
        await this.conn.close();
      } catch {
        // ignore
      }
      this.conn = null;
    }
  }
}
