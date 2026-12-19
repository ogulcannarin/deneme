import { describe, it, expect } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL } from './sandbox_services';
import { BatchWorker, BatchReport } from './batch_worker';

async function put(queue: string, texts: string[]): Promise<void> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createConfirmChannel();
    await ch.assertQueue(queue, { durable: true });
    for (const t of texts) ch.sendToQueue(queue, Buffer.from(t));
    await ch.waitForConfirms();
    await ch.close();
  } finally {
    await conn.close();
  }
}

async function depth(queue: string): Promise<number> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    const q: any = await ch.checkQueue(queue);
    await ch.close();
    return q.messageCount;
  } finally {
    await conn.close();
  }
}

async function open(queue: string, size: number): Promise<BatchWorker> {
  const w = new BatchWorker(AMQP_URL, queue, size);
  await w.init();
  return w;
}

function recorder(refuse: (records: string[]) => number[] | void = () => undefined) {
  const calls: string[][] = [];
  const handler = async (records: string[]): Promise<number[] | void> => {
    calls.push(records);
    return refuse(records);
  };
  return { calls, handler };
}

describe('constructor', () => {
  it('batchSize 0 is rejected with RangeError', () => {
    expect(() => new BatchWorker(AMQP_URL, 'bw_c0', 0)).toThrow(RangeError);
  });

  it('batchSize 501 is rejected with RangeError', () => {
    expect(() => new BatchWorker(AMQP_URL, 'bw_c501', 501)).toThrow(RangeError);
  });

  it('a batchSize that is not a whole number, such as 1.5, is rejected with RangeError', () => {
    expect(() => new BatchWorker(AMQP_URL, 'bw_cfrac', 1.5)).toThrow(RangeError);
  });

  it('batchSize 1 and batchSize 500 are both accepted and hand over a single added record', async () => {
    const w1 = await open('bw_c1', 1);
    await w1.add('one');
    const r1 = recorder();
    expect(await w1.next(r1.handler)).toBe(1);
    expect(r1.calls).toEqual([['one']]);
    await w1.close();
    const w500 = await open('bw_c500', 500);
    await w500.add('many');
    const r500 = recorder();
    expect(await w500.next(r500.handler)).toBe(1);
    expect(r500.calls).toEqual([['many']]);
    await w500.close();
  });
});

describe('init and add', () => {
  it('init creates the queues queue and queue plus .bad, both empty', async () => {
    const w = await open('bw_init', 1);
    expect(await depth('bw_init')).toBe(0);
    expect(await depth('bw_init.bad')).toBe(0);
    await w.close();
  });

  it('add puts the record text into queue', async () => {
    const w = await open('bw_add', 2);
    await w.add('hello');
    expect(await depth('bw_add')).toBe(1);
    const r = recorder();
    await w.next(r.handler);
    expect(r.calls).toEqual([['hello']]);
    await w.close();
  });

  it('a text message another program put into queue is handed to the handler as a record', async () => {
    await put('bw_other', ['x']);
    const w = await open('bw_other', 2);
    const r = recorder();
    expect(await w.next(r.handler)).toBe(1);
    expect(r.calls).toEqual([['x']]);
    await w.close();
  });
});

describe('next', () => {
  it('next hands over at most batchSize records, the oldest first, and leaves the rest queued', async () => {
    const w = await open('bw_n1', 3);
    for (const t of ['a', 'b', 'c', 'd', 'e']) await w.add(t);
    const r = recorder();
    expect(await w.next(r.handler)).toBe(3);
    expect(r.calls).toEqual([['a', 'b', 'c']]);
    expect(await depth('bw_n1')).toBe(2);
    await w.close();
  });

  it('next hands over fewer records than batchSize when fewer are waiting, without waiting for more', async () => {
    const w = await open('bw_n2', 5);
    await w.add('a');
    await w.add('b');
    const r = recorder();
    expect(await w.next(r.handler)).toBe(2);
    expect(r.calls).toEqual([['a', 'b']]);
    await w.close();
  });

  it('next returns the number of records it handed over', async () => {
    const w = await open('bw_n3', 2);
    for (const t of ['a', 'b', 'c']) await w.add(t);
    expect(await w.next(async () => undefined)).toBe(2);
    await w.close();
  });

  it('next on an empty queue returns 0 and does not call the handler', async () => {
    const w = await open('bw_n4', 2);
    const r = recorder();
    expect(await w.next(r.handler)).toBe(0);
    expect(r.calls).toEqual([]);
    await w.close();
  });

  it('a handler returning nothing finishes every record of the batch', async () => {
    const w = await open('bw_n5', 2);
    await w.add('a');
    await w.add('b');
    expect(await w.next(async () => {})).toBe(2);
    expect(await depth('bw_n5')).toBe(0);
    expect(await depth('bw_n5.bad')).toBe(0);
    await w.close();
  });

  it('a handler returning an empty array finishes every record of the batch', async () => {
    const w = await open('bw_n6', 2);
    await w.add('a');
    await w.add('b');
    expect(await w.next(async () => [])).toBe(2);
    expect(await depth('bw_n6')).toBe(0);
    expect(await depth('bw_n6.bad')).toBe(0);
    await w.close();
  });

  it('indices returned by the handler are counted from 0, so index 0 moves the first record to queue plus .bad', async () => {
    const w = await open('bw_n7', 3);
    for (const t of ['a', 'b', 'c']) await w.add(t);
    const r = recorder(() => [0]);
    expect(await w.next(r.handler)).toBe(3);
    const bad = await w.takeBad();
    expect(bad).toEqual(['a']);
    await w.close();
  });

  it('every index the handler returns is moved to queue plus .bad in batch order and the other records are finished', async () => {
    const w = await open('bw_n8', 4);
    for (const t of ['a', 'b', 'c', 'd']) await w.add(t);
    expect(await w.next(async () => [1, 3])).toBe(4);
    expect(await depth('bw_n8')).toBe(0);
    expect(await w.takeBad()).toEqual(['b', 'd']);
    await w.close();
  });

  it('when the handler rejects, next rejects with the same error and the whole batch is requeued in original order ahead of newer records', async () => {
    const w = await open('bw_n9', 2);
    for (const t of ['a', 'b', 'c']) await w.add(t);
    const err = new Error('boom');
    await expect(
      w.next(async () => {
        throw err;
      })
    ).rejects.toBe(err);
    expect(await depth('bw_n9')).toBe(3);
    expect(await depth('bw_n9.bad')).toBe(0);
    const r = recorder();
    await w.next(r.handler);
    expect(r.calls).toEqual([['a', 'b']]);
    await w.close();
  });

  it('an index equal to the batch length makes next reject with RangeError and requeues the whole batch in original order', async () => {
    const w = await open('bw_n11', 2);
    for (const t of ['a', 'b', 'c']) await w.add(t);
    await expect(w.next(async () => [2])).rejects.toBeInstanceOf(RangeError);
    expect(await depth('bw_n11')).toBe(3);
    const r = recorder();
    await w.next(r.handler);
    expect(r.calls).toEqual([['a', 'b']]);
    await w.close();
  });

  it('a negative index makes next reject with RangeError and requeues the whole batch', async () => {
    const w = await open('bw_n12', 2);
    for (const t of ['a', 'b', 'c']) await w.add(t);
    await expect(w.next(async () => [-1])).rejects.toBeInstanceOf(RangeError);
    expect(await depth('bw_n12')).toBe(3);
    expect(await depth('bw_n12.bad')).toBe(0);
    await w.close();
  });

  it('records of a batch whose handler is still running when close is called become available again', async () => {
    const w = await open('bw_n13', 2);
    await w.add('a');
    await w.add('b');
    let signal: () => void = () => undefined;
    const up = new Promise<void>((resolve) => {
      signal = () => resolve();
    });
    void w.next(async () => {
      signal();
      return new Promise<void>(() => undefined);
    });
    await up;
    await w.close();
    const w2 = await open('bw_n13', 2);
    const r = recorder();
    expect(await w2.next(r.handler)).toBe(2);
    expect(r.calls).toEqual([['a', 'b']]);
    await w2.close();
  });
});

describe('takeBad', () => {
  it('takeBad returns the texts of queue plus .bad oldest first and removes them', async () => {
    const w = await open('bw_t1', 2);
    for (const t of ['a', 'b', 'c', 'd']) await w.add(t);
    await w.next(async () => [0, 1]);
    await w.next(async () => [0]);
    expect(await w.takeBad()).toEqual(['a', 'b', 'c']);
    expect(await w.takeBad()).toEqual([]);
    await w.close();
  });

  it('takeBad on an empty bad queue returns an empty array', async () => {
    const w = await open('bw_t2', 2);
    expect(await w.takeBad()).toEqual([]);
    await w.close();
  });
});

describe('drain', () => {
  it('drain hands over every record and reports the handler calls, the records handed over and the bad records', async () => {
    const w = await open('bw_d1', 2);
    for (const t of ['a', 'b', 'c', 'd', 'e']) await w.add(t);
    const r = recorder();
    const rep: BatchReport = await w.drain(r.handler);
    expect(rep).toEqual({ batches: 3, handled: 5, bad: 0 });
    expect(r.calls).toEqual([['a', 'b'], ['c', 'd'], ['e']]);
    expect(await depth('bw_d1')).toBe(0);
    await w.close();
  });

  it('drain counts the refused records of each batch as bad', async () => {
    const w = await open('bw_d2', 2);
    for (const t of ['a', 'b', 'c', 'd']) await w.add(t);
    const rep: BatchReport = await w.drain(async () => [0]);
    expect(rep).toEqual({ batches: 2, handled: 4, bad: 2 });
    expect(await w.takeBad()).toEqual(['a', 'c']);
    await w.close();
  });

  it('drain on an empty queue reports 0 batches, 0 handled and 0 bad', async () => {
    const w = await open('bw_d3', 2);
    const rep: BatchReport = await w.drain(async () => undefined);
    expect(rep).toEqual({ batches: 0, handled: 0, bad: 0 });
    await w.close();
  });

  it('drain rejects with the handler own error when the handler rejects, and the batch stays in queue', async () => {
    const w = await open('bw_d4', 2);
    for (const t of ['a', 'b', 'c']) await w.add(t);
    const err = new Error('boom');
    await expect(
      w.drain(async () => {
        throw err;
      })
    ).rejects.toBe(err);
    expect(await depth('bw_d4')).toBe(3);
    await w.close();
  });

  it('drain rejects with RangeError when the handler returns an index not in the batch', async () => {
    const w = await open('bw_d5', 2);
    await w.add('a');
    await w.add('b');
    await expect(w.drain(async () => [5])).rejects.toBeInstanceOf(RangeError);
    expect(await depth('bw_d5')).toBe(2);
    await w.close();
  });
});
