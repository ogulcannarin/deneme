// @ts-ignore
import amqp from 'amqplib';
import type { Order } from './order_repository';

// Resolves to the runtime Node Buffer global (declare emits nothing).
declare const Buffer: any;

export interface EventPublisher {
  publish(order: Order): Promise<void>;
}

export class OrderEventPublisher implements EventPublisher {
  constructor(private readonly amqpUrl: string, private readonly queue: string) {}

  async publish(order: Order): Promise<void> {
    const conn: any = await amqp.connect(this.amqpUrl);
    try {
      const ch: any = await conn.createConfirmChannel();
      await ch.assertQueue(this.queue, { durable: true });
      const body = { type: 'order.created', id: order.id, orderId: order.id };
      ch.sendToQueue(this.queue, Buffer.from(JSON.stringify(body)), {
        persistent: true,
        contentType: 'application/json',
      });
      await ch.waitForConfirms();
      await ch.close();
    } finally {
      await conn.close();
    }
  }
}
