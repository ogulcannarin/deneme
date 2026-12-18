// @ts-ignore
import amqp from 'amqplib';
import type { OrderStore } from './order_repository';

function parseOrderId(text: string): number | undefined {
  let body: any;
  try {
    body = JSON.parse(text);
  } catch {
    return undefined;
  }
  if (body === null || typeof body !== 'object') return undefined;
  const candidate = body.orderId !== undefined ? body.orderId : body.id;
  if (typeof candidate === 'number' && Number.isInteger(candidate) && candidate > 0) {
    return candidate;
  }
  return undefined;
}

export class OrderConsumer {
  private conn: any = null;
  private channel: any = null;

  constructor(
    private readonly store: OrderStore,
    private readonly amqpUrl: string,
    private readonly queue: string
  ) {}

  async start(): Promise<void> {
    if (this.channel) return;
    const conn: any = await amqp.connect(this.amqpUrl);
    conn.on('error', () => {});
    const ch: any = await conn.createChannel();
    ch.on('error', () => {});
    await ch.assertQueue(this.queue, { durable: true });
    await ch.prefetch(1);
    this.conn = conn;
    this.channel = ch;
    await ch.consume(
      this.queue,
      (msg: any) => {
        void this.handle(ch, msg);
      },
      { noAck: false }
    );
  }

  async stop(): Promise<void> {
    const ch = this.channel;
    const conn = this.conn;
    this.channel = null;
    this.conn = null;
    if (ch) await ch.close().catch(() => {});
    if (conn) await conn.close().catch(() => {});
  }

  private async handle(ch: any, msg: any): Promise<void> {
    if (msg === null || msg === undefined) return;
    let id: number | undefined;
    try {
      id = parseOrderId(msg.content.toString());
    } catch {
      id = undefined;
    }
    if (id === undefined) {
      // Malformed event: it can never be processed, so drop it.
      this.safeAck(ch, msg);
      return;
    }
    try {
      const order = await this.store.findById(id);
      if (order !== undefined && order.status !== 'processed') {
        await this.store.markProcessed(id);
      }
      this.safeAck(ch, msg);
    } catch {
      // Handling failed: requeue so the message is delivered again.
      this.safeNack(ch, msg);
    }
  }

  private safeAck(ch: any, msg: any): void {
    try {
      ch.ack(msg);
    } catch {
      // channel already closed; the broker will redeliver an unacked message
    }
  }

  private safeNack(ch: any, msg: any): void {
    try {
      ch.nack(msg, false, true);
    } catch {
      // channel already closed; the broker will redeliver an unacked message
    }
  }
}
