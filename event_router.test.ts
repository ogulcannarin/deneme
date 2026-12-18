import { describe, it, expect } from 'vitest';
import { topicMatches, EventBus } from './event_router';
import { AMQP_URL } from './sandbox_services';

let counter = 0;
function unique(prefix: string): string {
  counter += 1;
  return `${prefix}_${counter}`;
}

async function openBus(exchange: string): Promise<EventBus> {
  const bus = new EventBus(AMQP_URL, exchange);
  await bus.init();
  return bus;
}

describe('topicMatches', () => {
  it('returns a boolean synchronously without any broker connection', () => {
    const result = topicMatches('order.*', 'order.created');
    expect(typeof result).toBe('boolean');
    expect(result).toBe(true);
  });

  it('* matches exactly one word: order.* matches order.created', () => {
    expect(topicMatches('order.*', 'order.created')).toBe(true);
  });

  it('* does not match two words: order.* does not match order.created.eu', () => {
    expect(topicMatches('order.*', 'order.created.eu')).toBe(false);
  });

  it('* does not match zero words: order.* does not match order', () => {
    expect(topicMatches('order.*', 'order')).toBe(false);
  });

  it('# matches zero words: order.# matches order', () => {
    expect(topicMatches('order.#', 'order')).toBe(true);
  });

  it('# matches several words: order.# matches order.a.b', () => {
    expect(topicMatches('order.#', 'order.a.b')).toBe(true);
  });

  it('leading #: #.eu matches eu', () => {
    expect(topicMatches('#.eu', 'eu')).toBe(true);
  });

  it('leading #: #.eu matches a.b.eu and does not match eu.x', () => {
    expect(topicMatches('#.eu', 'a.b.eu')).toBe(true);
    expect(topicMatches('#.eu', 'eu.x')).toBe(false);
  });

  it('literal words must match exactly: order.created does not match order.deleted', () => {
    expect(topicMatches('order.created', 'order.deleted')).toBe(false);
    expect(topicMatches('order.created', 'order.created')).toBe(true);
  });

  it('* in the middle matches exactly one word: a.*.c matches a.b.c but not a.c', () => {
    expect(topicMatches('a.*.c', 'a.b.c')).toBe(true);
    expect(topicMatches('a.*.c', 'a.c')).toBe(false);
  });

  it('# alone matches any routing key', () => {
    expect(topicMatches('#', 'a.b.c')).toBe(true);
  });

  it('# in the middle matches zero words: a.#.c matches a.c', () => {
    expect(topicMatches('a.#.c', 'a.c')).toBe(true);
  });

  it('a pattern with more words than the routing key does not match: a.b does not match a', () => {
    expect(topicMatches('a.b', 'a')).toBe(false);
  });
});

describe('EventBus', () => {
  it('init and subscribe: a message published after init reaches the subscribed queue', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['order.*']);
      const delivered = await bus.publish('order.created', { id: 1 });
      expect(delivered).toBe(true);
      const got = await bus.pull(q, 10);
      expect(got).toEqual([{ routingKey: 'order.created', payload: { id: 1 } }]);
    } finally {
      await bus.close();
    }
  });

  it('subscribe binds each pattern: each pattern routes its own messages to the queue', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['order.*', 'refund.#']);
      expect(await bus.publish('refund.a.b', 'r')).toBe(true);
      expect(await bus.publish('order.x', 'o')).toBe(true);
      const got = await bus.pull(q, 10);
      expect(got.map((m) => m.routingKey)).toEqual(['refund.a.b', 'order.x']);
    } finally {
      await bus.close();
    }
  });

  it('publish resolves false when no binding matches the routing key', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['order.*', 'refund.#']);
      expect(await bus.publish('user.deleted', {})).toBe(false);
      expect(await bus.pull(q, 10)).toEqual([]);
    } finally {
      await bus.close();
    }
  });

  it('publish resolves true when the message reached at least one queue', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['order.*']);
      expect(await bus.publish('order.paid', { n: 2 })).toBe(true);
    } finally {
      await bus.close();
    }
  });

  it('a message matching two queues is delivered to both, and publish resolves true', async () => {
    const ex = unique('ex');
    const q1 = unique('q');
    const q2 = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q1, ['order.#']);
      await bus.subscribe(q2, ['#']);
      expect(await bus.publish('order.created', { id: 7 })).toBe(true);
      expect(await bus.pull(q1, 10)).toEqual([{ routingKey: 'order.created', payload: { id: 7 } }]);
      expect(await bus.pull(q2, 10)).toEqual([{ routingKey: 'order.created', payload: { id: 7 } }]);
    } finally {
      await bus.close();
    }
  });

  it('payload is sent as JSON and pulled back equal: nested objects, arrays, strings and numbers', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['data.#']);
      const payload = { name: 'x', list: [1, 2, { deep: true }], count: 3.5, nothing: null };
      await bus.publish('data.item', payload);
      await bus.publish('data.text', 'hello');
      const got = await bus.pull(q, 10);
      expect(got).toEqual([
        { routingKey: 'data.item', payload },
        { routingKey: 'data.text', payload: 'hello' },
      ]);
    } finally {
      await bus.close();
    }
  });

  it('pull returns messages in arrival order', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['seq.*']);
      await bus.publish('seq.a', 1);
      await bus.publish('seq.b', 2);
      await bus.publish('seq.c', 3);
      const got = await bus.pull(q, 10);
      expect(got.map((m) => m.payload)).toEqual([1, 2, 3]);
      expect(got.map((m) => m.routingKey)).toEqual(['seq.a', 'seq.b', 'seq.c']);
    } finally {
      await bus.close();
    }
  });

  it('pull takes at most max messages and leaves the rest in the queue', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['seq.*']);
      await bus.publish('seq.a', 1);
      await bus.publish('seq.b', 2);
      await bus.publish('seq.c', 3);
      const first = await bus.pull(q, 2);
      expect(first.map((m) => m.payload)).toEqual([1, 2]);
      const second = await bus.pull(q, 10);
      expect(second.map((m) => m.payload)).toEqual([3]);
    } finally {
      await bus.close();
    }
  });

  it('pull with max equal to the number of waiting messages returns all of them', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['seq.*']);
      await bus.publish('seq.a', 1);
      await bus.publish('seq.b', 2);
      const got = await bus.pull(q, 2);
      expect(got.map((m) => m.payload)).toEqual([1, 2]);
      expect(await bus.pull(q, 2)).toEqual([]);
    } finally {
      await bus.close();
    }
  });

  it('pull does not return a message already pulled', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['seq.*']);
      await bus.publish('seq.a', 'only');
      expect(await bus.pull(q, 5)).toEqual([{ routingKey: 'seq.a', payload: 'only' }]);
      expect(await bus.pull(q, 5)).toEqual([]);
    } finally {
      await bus.close();
    }
  });

  it('pull returns an empty array when the queue has no waiting messages', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['seq.*']);
      expect(await bus.pull(q, 10)).toEqual([]);
    } finally {
      await bus.close();
    }
  });

  it('a message published by one EventBus is received by a subscription made through another on the same exchange', async () => {
    const ex = unique('ex');
    const q = unique('q');
    const publisher = await openBus(ex);
    const consumer = await openBus(ex);
    try {
      await consumer.subscribe(q, ['order.*']);
      expect(await publisher.publish('order.shipped', { id: 9 })).toBe(true);
      expect(await consumer.pull(q, 10)).toEqual([{ routingKey: 'order.shipped', payload: { id: 9 } }]);
    } finally {
      await publisher.close();
      await consumer.close();
    }
  });

  it('close resolves to undefined after closing the channel and connection', async () => {
    const bus = await openBus(unique('ex'));
    await expect(bus.close()).resolves.toBeUndefined();
  });

  it('example: subscribe billing with order.* and refund.#, then publish order.created and user.deleted', async () => {
    const ex = unique('ex');
    const q = 'billing';
    const bus = await openBus(ex);
    try {
      await bus.subscribe(q, ['order.*', 'refund.#']);
      expect(await bus.publish('order.created', { id: 1 })).toBe(true);
      expect(await bus.pull(q, 10)).toEqual([{ routingKey: 'order.created', payload: { id: 1 } }]);
      expect(await bus.publish('user.deleted', {})).toBe(false);
    } finally {
      await bus.close();
    }
  });
});
