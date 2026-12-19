// @ts-ignore
import amqp from 'amqplib';

export interface TakenTask {
  readonly text: string;
  readonly priority: number;
  readonly attempt: number;
  done(): Promise<void>;
  retry(): Promise<'queued' | 'failed'>;
}

const MAX_ATTEMPTS = 3;

// Message bodies are JSON-encoded so that every string, including lone
// surrogates and the empty string, survives the round trip unchanged.
function encodeText(text: string): Buffer {
  return Buffer.from(JSON.stringify(text), 'utf8');
}

function decodeText(content: Buffer): string {
  return JSON.parse(content.toString('utf8')) as string;
}

function checkPriority(priority: number): void {
  if (typeof priority !== 'number' || !Number.isInteger(priority) || priority < 0 || priority > 9) {
    throw new RangeError('priority must be an integer between 0 and 9');
  }
}

export class PriorityTasks {
  // The AMQP connection and channel are typed loosely on purpose: the amqplib
  // typings are not a dependency of this module.
  private conn: any = null;
  private ch: any = null;
  private readonly failedQueue: string;

  constructor(private readonly amqpUrl: string, private readonly queue: string) {
    this.failedQueue = `${queue}.failed`;
  }

  private channel(): any {
    if (this.ch === null) {
      throw new Error('PriorityTasks is not initialised or has been closed');
    }
    return this.ch;
  }

  async init(): Promise<void> {
    if (this.ch !== null) {
      return;
    }
    const conn: any = await (amqp as any).connect(this.amqpUrl);
    try {
      const ch: any = await conn.createConfirmChannel();
      await ch.assertQueue(this.queue, {
        durable: true,
        arguments: { 'x-max-priority': 9 },
      });
      await ch.assertQueue(this.failedQueue, { durable: true });
      this.conn = conn;
      this.ch = ch;
    } catch (err) {
      await conn.close();
      throw err;
    }
  }

  async add(text: string, priority: number): Promise<void> {
    checkPriority(priority);
    const ch = this.channel();
    ch.sendToQueue(this.queue, encodeText(text), {
      persistent: true,
      priority,
      headers: { attempt: 1 },
    });
    await ch.waitForConfirms();
  }

  async take(): Promise<TakenTask | null> {
    const ch = this.channel();
    const msg: any = await ch.get(this.queue, { noAck: false });
    if (!msg) {
      return null;
    }
    return this.wrap(msg);
  }

  private wrap(msg: any): TakenTask {
    const ch = this.channel();
    const queue = this.queue;
    const failedQueue = this.failedQueue;
    const text = decodeText(msg.content as Buffer);
    const priority: number = Number(msg.properties?.priority ?? 0);
    const headers: Record<string, unknown> = msg.properties?.headers ?? {};
    const attempt: number = Number(headers['attempt'] ?? 1);
    let settled = false;

    return {
      text,
      priority,
      attempt,
      async done(): Promise<void> {
        if (settled) {
          throw new Error('task has already been settled');
        }
        settled = true;
        ch.ack(msg);
      },
      async retry(): Promise<'queued' | 'failed'> {
        if (settled) {
          throw new Error('task has already been settled');
        }
        settled = true;
        if (attempt >= MAX_ATTEMPTS) {
          ch.sendToQueue(failedQueue, encodeText(text), { persistent: true });
          await ch.waitForConfirms();
          ch.ack(msg);
          return 'failed';
        }
        const newPriority = Math.max(0, priority - 1);
        ch.sendToQueue(queue, encodeText(text), {
          persistent: true,
          priority: newPriority,
          headers: { attempt: attempt + 1 },
        });
        await ch.waitForConfirms();
        ch.ack(msg);
        return 'queued';
      },
    };
  }

  async waiting(): Promise<number> {
    const ch = this.channel();
    const info: any = await ch.checkQueue(this.queue);
    return Number(info.messageCount);
  }

  async takeFailed(): Promise<string | null> {
    const ch = this.channel();
    const msg: any = await ch.get(this.failedQueue, { noAck: false });
    if (!msg) {
      return null;
    }
    ch.ack(msg);
    return decodeText(msg.content as Buffer);
  }

  async close(): Promise<void> {
    const ch = this.ch;
    const conn = this.conn;
    this.ch = null;
    this.conn = null;
    // Closing the channel makes the broker requeue any unacknowledged tasks
    // with their original priority and attempt header.
    if (ch !== null) {
      await ch.close();
    }
    if (conn !== null) {
      await conn.close();
    }
  }
}
