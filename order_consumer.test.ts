import { describe, it, expect } from 'vitest';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { OrderRepository, OrderStore, Order } from './order_repository';
import { OrderEventPublisher, EventPublisher } from './order_event_publisher';
import { OrderService } from './order_placement';
import { OrderConsumer } from './order_consumer';

async function waitUntil(check: () => Promise<boolean>, label: string): Promise<void> {
  for (let i = 0; i < 150; i++) {
    if (await check()) return;
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error('timed out waiting for ' + label);
}

function countingStore(inner: OrderRepository, failFirst: number) {
  const counter = { markProcessed: 0 };
  const store: OrderStore = {
    findById: (id: number) => inner.findById(id),
    markProcessed: async (id: number) => {
      counter.markProcessed += 1;
      if (counter.markProcessed <= failFirst) throw new Error('simulated failure');
      return inner.markProcessed(id);
    },
  };
  return { store, counter };
}

describe('order repository', () => {
  it('save returns an order with a numeric id, status created and the given customer and items', async () => {
    const repo = new OrderRepository(DATABASE_URL);
    try {
      const o = await repo.save({ customerId: 'cust-1', items: ['apple', 'pear'] });
      expect(typeof o.id).toBe('number');
      expect(o.status).toBe('created');
      expect(o.customerId).toBe('cust-1');
      expect(o.items).toEqual(['apple', 'pear']);
    } finally {
      await repo.close();
    }
  });

  it('an order saved by one repository instance is found by findById on another instance of the same database', async () => {
    const writer = new OrderRepository(DATABASE_URL);
    const reader = new OrderRepository(DATABASE_URL);
    try {
      const saved = await writer.save({ customerId: 'cust-persist', items: ['plum'] });
      const found = await reader.findById(saved.id);
      expect(found).toBeDefined();
      expect(found?.customerId).toBe('cust-persist');
      expect(found?.items).toEqual(['plum']);
      expect(found?.status).toBe('created');
    } finally {
      await writer.close();
      await reader.close();
    }
  });

  it('findById returns undefined for an id that was never saved', async () => {
    const repo = new OrderRepository(DATABASE_URL);
    try {
      expect(await repo.findById(-1)).toBeUndefined();
    } finally {
      await repo.close();
    }
  });

  it('markProcessed returns true for a saved order and afterwards findById shows status processed', async () => {
    const repo = new OrderRepository(DATABASE_URL);
    try {
      const saved = await repo.save({ customerId: 'cust-mp', items: ['fig'] });
      expect(await repo.markProcessed(saved.id)).toBe(true);
      const found = await repo.findById(saved.id);
      expect(found?.status).toBe('processed');
    } finally {
      await repo.close();
    }
  });

  it('markProcessed returns false for an id that was never saved', async () => {
    const repo = new OrderRepository(DATABASE_URL);
    try {
      expect(await repo.markProcessed(-1)).toBe(false);
    } finally {
      await repo.close();
    }
  });
});

describe('order event publishing', () => {
  it('an order.created event published before any consumer runs is still received and marks the order processed', async () => {
    const q = 'order.created.publish_before_consumer';
    const repo = new OrderRepository(DATABASE_URL);
    const publisher = new OrderEventPublisher(AMQP_URL, q);
    const consumer = new OrderConsumer(repo, AMQP_URL, q);
    try {
      const order = await repo.save({ customerId: 'cust-pub', items: ['kiwi'] });
      await publisher.publish(order);
      await consumer.start();
      await waitUntil(async () => (await repo.findById(order.id))?.status === 'processed', 'order processed');
      const found = await repo.findById(order.id);
      expect(found?.status).toBe('processed');
    } finally {
      await consumer.stop();
      await repo.close();
    }
  });
});

describe('order service', () => {
  it('createOrder returns an order with an id and status created, and stores it with status created when no consumer runs', async () => {
    const q = 'order.created.service_no_consumer';
    const repo = new OrderRepository(DATABASE_URL);
    const publisher = new OrderEventPublisher(AMQP_URL, q);
    const service = new OrderService(repo, publisher);
    try {
      const order = await service.createOrder({ customerId: 'cust-svc', items: ['lime'] });
      expect(order.status).toBe('created');
      expect(typeof order.id).toBe('number');
      expect(order.customerId).toBe('cust-svc');
      expect(order.items).toEqual(['lime']);
      const stored = await repo.findById(order.id);
      expect(stored?.status).toBe('created');
    } finally {
      await repo.close();
    }
  });

  it('createOrder saves the order before publishing its event, and publishes the id of the saved order', async () => {
    const repo = new OrderRepository(DATABASE_URL);
    const seen: Array<Order | undefined> = [];
    const publishedIds: number[] = [];
    const fake: EventPublisher = {
      publish: async (o: Order) => {
        seen.push(await repo.findById(o.id));
        publishedIds.push(o.id);
      },
    };
    const service = new OrderService(repo, fake);
    try {
      const order = await service.createOrder({ customerId: 'cust-order', items: ['mango'] });
      expect(publishedIds).toEqual([order.id]);
      expect(seen.length).toBe(1);
      expect(seen[0]).toBeDefined();
      expect(seen[0]?.id).toBe(order.id);
    } finally {
      await repo.close();
    }
  });
});

describe('order consumer', () => {
  it('the consumer sets the status of the order referenced by an order.created event to processed', async () => {
    const q = 'order.created.consumer_processes';
    const repo = new OrderRepository(DATABASE_URL);
    const publisher = new OrderEventPublisher(AMQP_URL, q);
    const service = new OrderService(repo, publisher);
    const consumer = new OrderConsumer(repo, AMQP_URL, q);
    try {
      await consumer.start();
      const order = await service.createOrder({ customerId: 'cust-cons', items: ['date'] });
      await waitUntil(async () => (await repo.findById(order.id))?.status === 'processed', 'order processed');
      const found = await repo.findById(order.id);
      expect(found?.status).toBe('processed');
    } finally {
      await consumer.stop();
      await repo.close();
    }
  });

  it('an order.created message delivered again after its order was processed does not process the order a second time', async () => {
    const q = 'order.created.duplicate';
    const repo = new OrderRepository(DATABASE_URL);
    const publisher = new OrderEventPublisher(AMQP_URL, q);
    const service = new OrderService(repo, publisher);
    const { store, counter } = countingStore(repo, 0);
    const consumer = new OrderConsumer(store, AMQP_URL, q);
    try {
      await consumer.start();
      const first = await service.createOrder({ customerId: 'cust-dup-a', items: ['cherry'] });
      await waitUntil(async () => (await repo.findById(first.id))?.status === 'processed', 'first order processed');
      await publisher.publish(first);
      const second = await service.createOrder({ customerId: 'cust-dup-b', items: ['grape'] });
      await waitUntil(async () => (await repo.findById(second.id))?.status === 'processed', 'second order processed');
      expect(counter.markProcessed).toBe(2);
    } finally {
      await consumer.stop();
      await repo.close();
    }
  });

  it('when handling fails the message is delivered again, and the order ends with status processed after the failures', async () => {
    const q = 'order.created.retry_twice';
    const repo = new OrderRepository(DATABASE_URL);
    const publisher = new OrderEventPublisher(AMQP_URL, q);
    const service = new OrderService(repo, publisher);
    const { store, counter } = countingStore(repo, 2);
    const consumer = new OrderConsumer(store, AMQP_URL, q);
    try {
      await consumer.start();
      const order = await service.createOrder({ customerId: 'cust-retry', items: ['melon'] });
      await waitUntil(async () => (await repo.findById(order.id))?.status === 'processed', 'order processed after retries');
      const found = await repo.findById(order.id);
      expect(found?.status).toBe('processed');
      expect(counter.markProcessed).toBe(3);
    } finally {
      await consumer.stop();
      await repo.close();
    }
  });

  it('a message whose handling fails once is not lost: the order still ends with status processed', async () => {
    const q = 'order.created.not_lost';
    const repo = new OrderRepository(DATABASE_URL);
    const publisher = new OrderEventPublisher(AMQP_URL, q);
    const service = new OrderService(repo, publisher);
    const { store, counter } = countingStore(repo, 1);
    const consumer = new OrderConsumer(store, AMQP_URL, q);
    try {
      await consumer.start();
      const order = await service.createOrder({ customerId: 'cust-lost', items: ['peach'] });
      await waitUntil(async () => (await repo.findById(order.id))?.status === 'processed', 'order processed after one failure');
      const found = await repo.findById(order.id);
      expect(found?.status).toBe('processed');
      expect(counter.markProcessed).toBe(2);
    } finally {
      await consumer.stop();
      await repo.close();
    }
  });
});
