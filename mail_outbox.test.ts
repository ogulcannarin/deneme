import { describe, it, expect, afterEach } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { MailOutbox } from './mail_outbox';

type Sender = (m: { id: number; to: string; subject: string; body: string }) => Promise<void>;

let seq = 0;
const opened: MailOutbox[] = [];

function newQueue(): string {
  seq += 1;
  return 'mail_test_q' + seq;
}

async function open(queue: string = newQueue()): Promise<MailOutbox> {
  const o = new MailOutbox(DATABASE_URL, AMQP_URL, queue);
  await o.init();
  opened.push(o);
  return o;
}

afterEach(async () => {
  for (const o of opened.splice(0)) {
    await o.close();
  }
});

const ok: Sender = async () => {};
const fail: Sender = async () => {
  throw new Error('smtp down');
};

async function rawConn(): Promise<{ conn: any; ch: any }> {
  const conn: any = await amqp.connect(AMQP_URL);
  const ch: any = await conn.createConfirmChannel();
  return { conn, ch };
}

async function rawGet(queue: string): Promise<any> {
  const { conn, ch } = await rawConn();
  try {
    return await ch.get(queue, { noAck: true });
  } finally {
    await ch.close();
    await conn.close();
  }
}

async function rawCount(queue: string): Promise<number> {
  const { conn, ch } = await rawConn();
  try {
    const info: any = await ch.checkQueue(queue);
    return info.messageCount;
  } finally {
    await ch.close();
    await conn.close();
  }
}

async function rawPublish(queue: string, id: number): Promise<void> {
  const { conn, ch } = await rawConn();
  try {
    await new Promise<void>((res, rej) => {
      ch.sendToQueue(queue, Buffer.from('{"id": ' + id + '}'), { persistent: true }, (e: any) => (e ? rej(e) : res()));
    });
  } finally {
    await ch.close();
    await conn.close();
  }
}

describe('MailOutbox', () => {
  it('init can be called again on an already initialised database without failing', async () => {
    const q = newQueue();
    const a = await open(q);
    const b = new MailOutbox(DATABASE_URL, AMQP_URL, newQueue());
    await b.init();
    opened.push(b);
    const id = await a.enqueue('ana@example.com', 'Hi', 'Hello');
    expect(await a.status(id)).toEqual({ status: 'queued', attempts: 0 });
  });

  it('two outboxes on one database with different queue names keep their mails separate', async () => {
    const a = await open();
    const b = await open();
    await a.enqueue('ana@example.com', 'Hi', 'Hello');
    expect(await b.processNext(ok)).toBeNull();
    expect(await b.stats()).toEqual({ queued: 0, sent: 0, failed: 0 });
    expect(await a.stats()).toEqual({ queued: 1, sent: 0, failed: 0 });
  });

  it('enqueue rejects an address not matching the pattern with RangeError', async () => {
    const o = await open();
    const bad = ['ana@', '@example.com', 'ana@example', 'ana example@x.com', 'a@b@c.com', 'ana@x. com', 'plain'];
    for (const to of bad) {
      await expect(o.enqueue(to, 'Hi', 'Hello')).rejects.toBeInstanceOf(RangeError);
    }
  });

  it('enqueue accepts the shortest matching address x@y.z', async () => {
    const o = await open();
    const id = await o.enqueue('x@y.z', 's', 'b');
    expect(Number.isInteger(id) && id > 0).toBe(true);
  });

  it('a rejected enqueue stores nothing and sends nothing', async () => {
    const o = await open();
    await expect(o.enqueue('not-an-address', 'Hi', 'Hello')).rejects.toBeInstanceOf(RangeError);
    expect(await o.stats()).toEqual({ queued: 0, sent: 0, failed: 0 });
    expect(await o.processNext(ok)).toBeNull();
  });

  it('enqueue stores the mail with status queued and 0 attempts', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    expect(await o.status(id)).toEqual({ status: 'queued', attempts: 0 });
  });

  it('enqueue publishes a persistent job whose body is exactly {"id": <id>}', async () => {
    const q = newQueue();
    const o = await open(q);
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    const msg: any = await rawGet(q);
    expect(msg).not.toBe(false);
    expect(msg.content.toString()).toBe('{"id": ' + id + '}');
    expect(msg.properties.deliveryMode).toBe(2);
  });

  it('enqueue resolves with a positive integer id', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    expect(Number.isInteger(id)).toBe(true);
    expect(id).toBeGreaterThan(0);
  });

  it('ids of consecutive enqueues are distinct and increase', async () => {
    const o = await open();
    const first = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    const second = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    expect(second).not.toBe(first);
    expect(second).toBeGreaterThan(first);
  });

  it('ids are unique across outboxes sharing one database', async () => {
    const a = await open();
    const b = await open();
    const ida = await a.enqueue('ana@example.com', 'Hi', 'Hello');
    const idb = await b.enqueue('bo@example.com', 'Hi', 'Hello');
    expect(ida).not.toBe(idb);
  });

  it('processNext resolves null and does not call send when the queue is empty', async () => {
    const o = await open();
    let calls = 0;
    const counting: Sender = async () => {
      calls += 1;
    };
    expect(await o.processNext(counting)).toBeNull();
    expect(calls).toBe(0);
  });

  it('processNext calls send with the mail as { id, to, subject, body }', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Greeting', 'Hello there');
    let seen: any = null;
    await o.processNext(async (m) => {
      seen = m;
    });
    expect(seen).toEqual({ id, to: 'ana@example.com', subject: 'Greeting', body: 'Hello there' });
  });

  it('processNext resolves with the id of the mail of the job it took, in queue order', async () => {
    const o = await open();
    const a = await o.enqueue('ana@example.com', 'A', 'a');
    const b = await o.enqueue('bo@example.com', 'B', 'b');
    expect(await o.processNext(ok)).toBe(a);
    expect(await o.processNext(ok)).toBe(b);
  });

  it('a successful send sets status sent and attempts to 1, and send is called once', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    let calls = 0;
    await o.processNext(async () => {
      calls += 1;
    });
    expect(calls).toBe(1);
    expect(await o.status(id)).toEqual({ status: 'sent', attempts: 1 });
  });

  it('a failing send below the limit keeps status queued and counts attempts', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    await o.processNext(fail);
    expect(await o.status(id)).toEqual({ status: 'queued', attempts: 1 });
    await o.processNext(fail);
    expect(await o.status(id)).toEqual({ status: 'queued', attempts: 2 });
  });

  it('the third failed send sets status failed with attempts 3, and send is called exactly three times', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    let calls = 0;
    const counting: Sender = async () => {
      calls += 1;
      throw new Error('smtp down');
    };
    for (let i = 0; i < 3; i++) {
      expect(await o.processNext(counting)).toBe(id);
    }
    expect(calls).toBe(3);
    expect(await o.status(id)).toEqual({ status: 'failed', attempts: 3 });
    expect(await o.processNext(counting)).toBeNull();
    expect(calls).toBe(3);
  });

  it('a failed send below the limit places a new job for the same id behind jobs already waiting', async () => {
    const o = await open();
    const a = await o.enqueue('ana@example.com', 'A', 'a');
    const b = await o.enqueue('bo@example.com', 'B', 'b');
    expect(await o.processNext(fail)).toBe(a);
    expect(await o.processNext(ok)).toBe(b);
    expect(await o.processNext(ok)).toBe(a);
    expect(await o.status(a)).toEqual({ status: 'sent', attempts: 2 });
  });

  it('a failure followed by a success leaves the mail sent with attempts 2', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    await o.processNext(fail);
    expect(await o.processNext(ok)).toBe(id);
    expect(await o.status(id)).toEqual({ status: 'sent', attempts: 2 });
  });

  it('processNext does not reject when send fails and resolves with the mail id', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    await expect(o.processNext(fail)).resolves.toBe(id);
  });

  it('a duplicate job for a sent mail is acknowledged, send is not called and the mail is unchanged', async () => {
    const q = newQueue();
    const o = await open(q);
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    await o.processNext(ok);
    await rawPublish(q, id);
    let calls = 0;
    const counting: Sender = async () => {
      calls += 1;
    };
    expect(await o.processNext(counting)).toBe(id);
    expect(calls).toBe(0);
    expect(await o.status(id)).toEqual({ status: 'sent', attempts: 1 });
    expect(await o.processNext(counting)).toBeNull();
  });

  it('a duplicate job for a failed mail is acknowledged without calling send', async () => {
    const q = newQueue();
    const o = await open(q);
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    for (let i = 0; i < 3; i++) {
      await o.processNext(fail);
    }
    await rawPublish(q, id);
    let calls = 0;
    const counting: Sender = async () => {
      calls += 1;
    };
    expect(await o.processNext(counting)).toBe(id);
    expect(calls).toBe(0);
    expect(await o.status(id)).toEqual({ status: 'failed', attempts: 3 });
  });

  it('after a successful job the queue holds no job, and after a failed job it holds exactly one job', async () => {
    const q1 = newQueue();
    const o1 = await open(q1);
    await o1.enqueue('ana@example.com', 'Hi', 'Hello');
    await o1.processNext(ok);
    await o1.close();
    opened.splice(opened.indexOf(o1), 1);
    expect(await rawCount(q1)).toBe(0);

    const q2 = newQueue();
    const o2 = await open(q2);
    await o2.enqueue('ana@example.com', 'Hi', 'Hello');
    await o2.processNext(fail);
    await o2.close();
    opened.splice(opened.indexOf(o2), 1);
    expect(await rawCount(q2)).toBe(1);
  });

  it('status returns null for an id that was never stored', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    expect(await o.status(id + 1000000)).toBeNull();
  });

  it('stats counts queued, sent and failed mails of this outbox only', async () => {
    const a = await open();
    const b = await open();
    const ida = await a.enqueue('ana@example.com', 'A', 'a');
    const idb = await a.enqueue('bo@example.com', 'B', 'b');
    const idc = await a.enqueue('cy@example.com', 'C', 'c');
    await b.enqueue('di@example.com', 'D', 'd');
    const sendOnlyA: Sender = async (m) => {
      if (m.id !== ida) throw new Error('smtp down');
    };
    for (let i = 0; i < 7; i++) {
      await a.processNext(sendOnlyA);
    }
    expect(await a.status(ida)).toEqual({ status: 'sent', attempts: 1 });
    expect(await a.status(idb)).toEqual({ status: 'failed', attempts: 3 });
    expect(await a.status(idc)).toEqual({ status: 'failed', attempts: 3 });
    expect(await a.stats()).toEqual({ queued: 0, sent: 1, failed: 2 });
    expect(await b.stats()).toEqual({ queued: 1, sent: 0, failed: 0 });
  });

  it('stats counts a mail still waiting as queued', async () => {
    const o = await open();
    await o.enqueue('ana@example.com', 'A', 'a');
    await o.enqueue('bo@example.com', 'B', 'b');
    await o.processNext(ok);
    expect(await o.stats()).toEqual({ queued: 1, sent: 1, failed: 0 });
  });

  it('the example sequence gives a mail id, then sent with attempts 1, then null', async () => {
    const o = await open();
    const id = await o.enqueue('ana@example.com', 'Hi', 'Hello');
    expect(await o.processNext(ok)).toBe(id);
    expect(await o.status(id)).toEqual({ status: 'sent', attempts: 1 });
    expect(await o.processNext(ok)).toBeNull();
  });

  it('close resolves without error', async () => {
    const o = await open();
    await o.enqueue('ana@example.com', 'Hi', 'Hello');
    await expect(o.close()).resolves.toBeUndefined();
    opened.splice(opened.indexOf(o), 1);
  });
});
