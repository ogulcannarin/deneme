import { describe, it, expect, afterEach } from 'vitest';
import amqp from 'amqplib';
import { ReportDesk } from './report_desk';
import type { Params } from './report_desk';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';

const open: ReportDesk[] = [];

afterEach(async () => {
  for (const d of open.splice(0)) {
    await d.close();
  }
});

async function desk(queue: string): Promise<ReportDesk> {
  const d = new ReportDesk(DATABASE_URL, AMQP_URL, queue);
  open.push(d);
  await d.init();
  return d;
}

async function withAmqp<T>(fn: (ch: any) => Promise<T>): Promise<T> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    return await fn(ch);
  } finally {
    await conn.close();
  }
}

async function publish(queue: string, body: string): Promise<void> {
  await withAmqp(async (ch) => {
    await ch.assertQueue(queue, { durable: true });
    ch.sendToQueue(queue, Buffer.from(body));
  });
}

async function messageCount(queue: string): Promise<number> {
  return withAmqp(async (ch) => {
    const info: any = await ch.checkQueue(queue);
    return info.messageCount as number;
  });
}

function recorder(): { calls: Array<[string, Params]>; build: (kind: string, params: Params) => Promise<string> } {
  const calls: Array<[string, Params]> = [];
  const build = async (kind: string, params: Params): Promise<string> => {
    calls.push([kind, params]);
    return 'R-' + kind;
  };
  return { calls, build };
}

describe('init', () => {
  it('init can be repeated on one desk and by another desk on the same queue', async () => {
    const d1 = await desk('q_init_repeat');
    const d2 = await desk('q_init_repeat');
    await d1.init();
    const r = await d2.request('k', { a: '1' });
    expect(r.fresh).toBe(true);
    expect(r.id).toBeGreaterThan(0);
  });

  it('desks with different queue names do not share reports, dedupe or jobs', async () => {
    const a = await desk('q_indep_a');
    const b = await desk('q_indep_b');
    const ra = await a.request('k', { x: '1' });
    const rb = await b.request('k', { x: '1' });
    expect(ra.fresh).toBe(true);
    expect(rb.fresh).toBe(true);
    expect(rb.id).not.toBe(ra.id);
    const again = await a.request('k', { x: '1' });
    expect(again).toEqual({ id: ra.id, fresh: false });
    const { build } = recorder();
    expect(await a.work(build)).toBe(ra.id);
    expect(await b.work(build)).toBe(rb.id);
    expect(await a.work(build)).toBeNull();
    expect(await b.work(build)).toBeNull();
  });
});

describe('request', () => {
  it('a new request creates a queued report and returns fresh true', async () => {
    const d = await desk('q_req_new');
    const r = await d.request('k', { a: '1' });
    expect(r.fresh).toBe(true);
    const st = await d.state(r.id);
    expect(st?.status).toBe('queued');
  });

  it('a new request publishes one job whose body is JSON with the report id', async () => {
    const q = 'q_req_job';
    const d = await desk(q);
    const r = await d.request('k', { a: '1' });
    const m: any = await withAmqp((ch) => ch.get(q, { noAck: true }));
    expect(m).not.toBe(false);
    expect(JSON.parse(m.content.toString())).toEqual({ id: r.id });
  });

  it('an identical request while the report is queued returns its id with fresh false and publishes no job', async () => {
    const q = 'q_req_dup_queued';
    const d = await desk(q);
    const first = await d.request('k', { a: '1' });
    const second = await d.request('k', { a: '1' });
    expect(second).toEqual({ id: first.id, fresh: false });
    expect(await messageCount(q)).toBe(1);
  });

  it('an identical request while the report is done returns its id with fresh false', async () => {
    const d = await desk('q_req_dup_done');
    const first = await d.request('k', { a: '1' });
    const { build } = recorder();
    expect(await d.work(build)).toBe(first.id);
    const again = await d.request('k', { a: '1' });
    expect(again).toEqual({ id: first.id, fresh: false });
  });

  it('params given in another key order count as identical', async () => {
    const d = await desk('q_req_order');
    const first = await d.request('k', { a: '1', b: '2' });
    const second = await d.request('k', { b: '2', a: '1' });
    expect(second).toEqual({ id: first.id, fresh: false });
  });

  it('params with a different value create a separate report with fresh true', async () => {
    const d = await desk('q_req_value');
    const first = await d.request('k', { a: '1' });
    const second = await d.request('k', { a: '2' });
    expect(second.fresh).toBe(true);
    expect(second.id).not.toBe(first.id);
  });

  it('a different kind with the same params creates a separate report with fresh true', async () => {
    const d = await desk('q_req_kind');
    const first = await d.request('k1', { a: '1' });
    const second = await d.request('k2', { a: '1' });
    expect(second.fresh).toBe(true);
    expect(second.id).not.toBe(first.id);
  });

  it('a failed report does not count: the same request then creates a new report with fresh true', async () => {
    const d = await desk('q_req_failed');
    const first = await d.request('k', { a: '1' });
    const failing = async (): Promise<string> => {
      throw new Error('boom');
    };
    expect(await d.work(failing)).toBe(first.id);
    const again = await d.request('k', { a: '1' });
    expect(again.fresh).toBe(true);
    expect(again.id).not.toBe(first.id);
  });

  it('five identical requests at the same moment from five desks create one report and one job', async () => {
    const q = 'q_race_multi';
    const desks: ReportDesk[] = [];
    for (let i = 0; i < 5; i++) {
      desks.push(await desk(q));
    }
    const results = await Promise.all(desks.map((d) => d.request('k', { a: '1' })));
    const ids = new Set(results.map((r) => r.id));
    expect(ids.size).toBe(1);
    expect(results.filter((r) => r.fresh).length).toBe(1);
    expect(await messageCount(q)).toBe(1);
    const st = await desks[0].state(results[0].id);
    expect(st?.status).toBe('queued');
  });

  it('five identical requests at the same moment on one desk create one report and one job', async () => {
    const q = 'q_race_single';
    const d = await desk(q);
    const results = await Promise.all([1, 2, 3, 4, 5].map(() => d.request('k', { a: '1' })));
    const ids = new Set(results.map((r) => r.id));
    expect(ids.size).toBe(1);
    expect(results.filter((r) => r.fresh).length).toBe(1);
    expect(await messageCount(q)).toBe(1);
  });
});

describe('work', () => {
  it('work returns null at once when no job is waiting', async () => {
    const d = await desk('q_work_empty');
    const { calls, build } = recorder();
    expect(await d.work(build)).toBeNull();
    expect(calls.length).toBe(0);
  });

  it('work takes the oldest job first and passes its kind and params to build', async () => {
    const d = await desk('q_work_order');
    const a = await d.request('alpha', { n: '1' });
    const b = await d.request('beta', { n: '2' });
    const { calls, build } = recorder();
    expect(await d.work(build)).toBe(a.id);
    expect(calls).toEqual([['alpha', { n: '1' }]]);
    expect(await d.work(build)).toBe(b.id);
    expect(calls[1]).toEqual(['beta', { n: '2' }]);
  });

  it('work stores the build result: state is done with that result and error null', async () => {
    const d = await desk('q_work_done');
    const r = await d.request('k', { a: '1' });
    const { build } = recorder();
    expect(await d.work(build)).toBe(r.id);
    expect(await d.state(r.id)).toEqual({ status: 'done', result: 'R-k', error: null });
  });

  it('work stores the message of an error thrown by build: state is failed with that error and result null', async () => {
    const d = await desk('q_work_failed');
    const r = await d.request('k', { a: '1' });
    const failing = async (): Promise<string> => {
      throw new Error('disk full');
    };
    expect(await d.work(failing)).toBe(r.id);
    expect(await d.state(r.id)).toEqual({ status: 'failed', result: null, error: 'disk full' });
  });

  it('work skips a job whose body is not JSON and processes the next job', async () => {
    const q = 'q_work_badjson';
    const d = await desk(q);
    await publish(q, 'not json{');
    const r = await d.request('k', { a: '1' });
    const { build } = recorder();
    expect(await d.work(build)).toBe(r.id);
  });

  it('work skips a job whose report id does not exist and processes the next job', async () => {
    const q = 'q_work_noreport';
    const d = await desk(q);
    await publish(q, '{"id": 987654321}');
    const r = await d.request('k', { a: '1' });
    const { build } = recorder();
    expect(await d.work(build)).toBe(r.id);
  });

  it('work skips a job whose report is no longer queued without calling build for it', async () => {
    const q = 'q_work_notqueued';
    const d = await desk(q);
    const r = await d.request('k', { a: '1' });
    const { calls, build } = recorder();
    expect(await d.work(build)).toBe(r.id);
    await publish(q, '{"id": ' + r.id + '}');
    expect(await d.work(build)).toBeNull();
    expect(calls.length).toBe(1);
  });

  it('work discards the job of a forgotten report without calling build', async () => {
    const d = await desk('q_work_forgotten');
    const r = await d.request('k', { a: '1' });
    expect(await d.forget(r.id)).toBe(true);
    const { calls, build } = recorder();
    expect(await d.work(build)).toBeNull();
    expect(calls.length).toBe(0);
  });

  it('work returns null after all waiting jobs have been processed', async () => {
    const d = await desk('q_work_drain');
    await d.request('a', { n: '1' });
    await d.request('b', { n: '2' });
    const { build } = recorder();
    expect(await d.work(build)).not.toBeNull();
    expect(await d.work(build)).not.toBeNull();
    expect(await d.work(build)).toBeNull();
  });

  it('work on a desk does not take jobs published for a desk with another queue name', async () => {
    const a = await desk('q_cross_a');
    const b = await desk('q_cross_b');
    const r = await a.request('k', { a: '1' });
    const { calls, build } = recorder();
    expect(await b.work(build)).toBeNull();
    expect(calls.length).toBe(0);
    expect(await a.work(build)).toBe(r.id);
  });
});

describe('state', () => {
  it('state of an unknown id is null', async () => {
    const d = await desk('q_state_unknown');
    expect(await d.state(987654321)).toBeNull();
  });

  it('state of a queued report has status queued and result and error null', async () => {
    const d = await desk('q_state_queued');
    const r = await d.request('k', { a: '1' });
    expect(await d.state(r.id)).toEqual({ status: 'queued', result: null, error: null });
  });
});

describe('forget', () => {
  it('forget returns true for an existing report and false when called again', async () => {
    const d = await desk('q_forget_bool');
    const r = await d.request('k', { a: '1' });
    expect(await d.forget(r.id)).toBe(true);
    expect(await d.forget(r.id)).toBe(false);
  });

  it('after forget the report state is null', async () => {
    const d = await desk('q_forget_state');
    const r = await d.request('k', { a: '1' });
    await d.forget(r.id);
    expect(await d.state(r.id)).toBeNull();
  });

  it('after forget the same request starts fresh with fresh true', async () => {
    const d = await desk('q_forget_fresh');
    const r = await d.request('k', { a: '1' });
    await d.forget(r.id);
    const again = await d.request('k', { a: '1' });
    expect(again.fresh).toBe(true);
  });
});

describe('desk lifecycle and types', () => {
  it('close resolves without error', async () => {
    const d = new ReportDesk(DATABASE_URL, AMQP_URL, 'q_close');
    await d.init();
    await expect(d.close()).resolves.toBeUndefined();
  });

  it('Params is a string-to-string record accepted by request and passed to build', async () => {
    const d = await desk('q_params_type');
    const p: Params = { x: 'one', y: 'two' };
    const r = await d.request('k', p);
    expect(r.fresh).toBe(true);
    const seen: Params[] = [];
    expect(
      await d.work(async (_kind: string, params: Params) => {
        seen.push(params);
        return 'ok';
      })
    ).toBe(r.id);
    expect(seen).toEqual([{ x: 'one', y: 'two' }]);
  });
});
