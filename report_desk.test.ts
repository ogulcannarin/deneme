import { describe, it, expect } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { ReportDesk } from './report_desk';

async function open(queue: string): Promise<ReportDesk> {
  const desk = new ReportDesk(DATABASE_URL, AMQP_URL, queue);
  await desk.init();
  return desk;
}

async function queueCount(queue: string): Promise<number> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    const ok: any = await ch.assertQueue(queue, { durable: true });
    return ok.messageCount;
  } finally {
    await conn.close();
  }
}

async function readJob(queue: string): Promise<string | null> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createChannel();
    await ch.assertQueue(queue, { durable: true });
    const msg: any = await ch.get(queue, { noAck: true });
    return msg === false ? null : msg.content.toString();
  } finally {
    await conn.close();
  }
}

async function publishRaw(queue: string, body: string): Promise<void> {
  const conn: any = await amqp.connect(AMQP_URL);
  try {
    const ch: any = await conn.createConfirmChannel();
    await ch.assertQueue(queue, { durable: true });
    ch.sendToQueue(queue, Buffer.from(body));
    await ch.waitForConfirms();
  } finally {
    await conn.close();
  }
}

const done = (text: string) => async (_kind: string, _params: Record<string, string>) => text;
const failing = (message: string) => async (_kind: string, _params: Record<string, string>): Promise<string> => {
  throw new Error(message);
};

describe('init', () => {
  it('init can be repeated on the same desk and by another desk on the same queue', async () => {
    const a = await open('q_init_repeat');
    const b = new ReportDesk(DATABASE_URL, AMQP_URL, 'q_init_repeat');
    try {
      await b.init();
      await a.init();
      await b.init();
      const r = await a.request('k', { x: '1' });
      expect(r.fresh).toBe(true);
    } finally {
      await a.close();
      await b.close();
    }
  });

  it('init creates the desk queue as a durable queue', async () => {
    const desk = await open('q_init_durable');
    const conn: any = await amqp.connect(AMQP_URL);
    try {
      const ch: any = await conn.createChannel();
      const ok: any = await ch.assertQueue('q_init_durable', { durable: true });
      expect(ok.messageCount).toBe(0);
      const other: any = await conn.createChannel();
      other.on('error', () => {});
      await expect(other.assertQueue('q_init_durable', { durable: false })).rejects.toBeInstanceOf(Error);
    } finally {
      await conn.close();
      await desk.close();
    }
  });
});

describe('request', () => {
  it('the first request creates a queued report and returns fresh true with a numeric id', async () => {
    const desk = await open('q_first');
    try {
      const r = await desk.request('sales', { month: '2024-01' });
      expect(typeof r.id).toBe('number');
      expect(r.fresh).toBe(true);
      const st = await desk.state(r.id);
      expect(st?.status).toBe('queued');
    } finally {
      await desk.close();
    }
  });

  it('an identical request while the report is queued returns the same id with fresh false', async () => {
    const desk = await open('q_dup_queued');
    try {
      const a = await desk.request('sales', { m: '1' });
      const b = await desk.request('sales', { m: '1' });
      expect(b.id).toBe(a.id);
      expect(b.fresh).toBe(false);
    } finally {
      await desk.close();
    }
  });

  it('an identical request after the report is done returns the same id with fresh false', async () => {
    const desk = await open('q_dup_done');
    try {
      const a = await desk.request('sales', { m: '1' });
      expect(await desk.work(done('ok'))).toBe(a.id);
      const b = await desk.request('sales', { m: '1' });
      expect(b.id).toBe(a.id);
      expect(b.fresh).toBe(false);
    } finally {
      await desk.close();
    }
  });

  it('the order of the keys in params does not change whether two requests are identical', async () => {
    const desk = await open('q_key_order');
    try {
      const a = await desk.request('sales', { a: '1', b: '2' });
      const b = await desk.request('sales', { b: '2', a: '1' });
      expect(b.id).toBe(a.id);
      expect(b.fresh).toBe(false);
    } finally {
      await desk.close();
    }
  });

  it('requests with different params create separate reports', async () => {
    const desk = await open('q_params_differ');
    try {
      const a = await desk.request('sales', { m: '1' });
      const b = await desk.request('sales', { m: '2' });
      expect(b.fresh).toBe(true);
      expect(b.id).not.toBe(a.id);
    } finally {
      await desk.close();
    }
  });

  it('requests with different kinds create separate reports', async () => {
    const desk = await open('q_kind_differs');
    try {
      const a = await desk.request('sales', { m: '1' });
      const b = await desk.request('stock', { m: '1' });
      expect(b.fresh).toBe(true);
      expect(b.id).not.toBe(a.id);
    } finally {
      await desk.close();
    }
  });

  it('a new report publishes exactly one job whose body is JSON with its id', async () => {
    const desk = await open('q_job');
    try {
      const r = await desk.request('k', {});
      const body = await readJob('q_job');
      expect(body).not.toBeNull();
      expect(JSON.parse(body as string)).toEqual({ id: r.id });
    } finally {
      await desk.close();
    }
  });

  it('an identical repeated request publishes no second job', async () => {
    const desk = await open('q_one_job');
    try {
      await desk.request('sales', { m: '1' });
      await desk.request('sales', { m: '1' });
      expect(await queueCount('q_one_job')).toBe(1);
    } finally {
      await desk.close();
    }
  });

  it('a failed report does not count: asking again creates a new report and job', async () => {
    const desk = await open('q_retry');
    try {
      const a = await desk.request('sales', { m: '1' });
      expect(await desk.work(failing('boom'))).toBe(a.id);
      expect(await queueCount('q_retry')).toBe(0);
      const b = await desk.request('sales', { m: '1' });
      expect(b.fresh).toBe(true);
      expect(b.id).not.toBe(a.id);
      expect(await queueCount('q_retry')).toBe(1);
    } finally {
      await desk.close();
    }
  });

  it('five identical requests from five desk instances create one report and one job', async () => {
    const q = 'q_five';
    const desks: ReportDesk[] = [];
    try {
      for (let i = 0; i < 5; i++) desks.push(await open(q));
      const results = await Promise.all(desks.map((d) => d.request('sales', { m: '1' })));
      expect(results.filter((r) => r.fresh).length).toBe(1);
      expect(new Set(results.map((r) => r.id)).size).toBe(1);
      expect(await queueCount(q)).toBe(1);
    } finally {
      for (const d of desks) await d.close();
    }
  });

  it('desks with different queue names are independent for requests and work', async () => {
    const a = await open('q_indep_a');
    const b = await open('q_indep_b');
    try {
      const ra = await a.request('sales', { m: '1' });
      const rb = await b.request('sales', { m: '1' });
      expect(ra.fresh).toBe(true);
      expect(rb.fresh).toBe(true);
      expect(rb.id).not.toBe(ra.id);
      expect(await a.work(done('A'))).toBe(ra.id);
      expect(await b.work(done('B'))).toBe(rb.id);
      expect((await a.state(ra.id))?.result).toBe('A');
      expect((await b.state(rb.id))?.result).toBe('B');
    } finally {
      await a.close();
      await b.close();
    }
  });

  it('a request after forget starts a fresh report', async () => {
    const desk = await open('q_after_forget');
    try {
      const a = await desk.request('sales', { m: '1' });
      expect(await desk.forget(a.id)).toBe(true);
      const b = await desk.request('sales', { m: '1' });
      expect(b.fresh).toBe(true);
      expect(b.id).not.toBe(a.id);
    } finally {
      await desk.close();
    }
  });

  it('a report created by one desk is readable through another desk on the same queue', async () => {
    const d1 = await open('q_shared');
    const d2 = await open('q_shared');
    try {
      const r = await d1.request('sales', { m: '1' });
      const st = await d2.state(r.id);
      expect(st?.status).toBe('queued');
      const again = await d2.request('sales', { m: '1' });
      expect(again.id).toBe(r.id);
      expect(again.fresh).toBe(false);
    } finally {
      await d1.close();
      await d2.close();
    }
  });
});

describe('work', () => {
  it('work on a queue with no waiting job returns null at once', async () => {
    const desk = await open('q_empty');
    try {
      expect(await desk.work(done('x'))).toBeNull();
    } finally {
      await desk.close();
    }
  });

  it('work takes the oldest job first', async () => {
    const desk = await open('q_order');
    try {
      const a = await desk.request('k', { n: '1' });
      const b = await desk.request('k', { n: '2' });
      expect(await desk.work(done('x'))).toBe(a.id);
      expect(await desk.work(done('x'))).toBe(b.id);
    } finally {
      await desk.close();
    }
  });

  it('work passes the kind and params of the report to build', async () => {
    const desk = await open('q_args');
    const calls: Array<{ kind: string; params: Record<string, string> }> = [];
    try {
      await desk.request('invoice', { b: '2', a: '1' });
      await desk.work(async (kind, params) => {
        calls.push({ kind, params });
        return 'ok';
      });
      expect(calls).toEqual([{ kind: 'invoice', params: { a: '1', b: '2' } }]);
    } finally {
      await desk.close();
    }
  });

  it('a successful build stores its result as done', async () => {
    const desk = await open('q_success');
    try {
      const r = await desk.request('sales', { m: '1' });
      await desk.work(done('R1'));
      const st = await desk.state(r.id);
      expect(st).toEqual({ status: 'done', result: 'R1', error: null });
    } finally {
      await desk.close();
    }
  });

  it('an error thrown by build stores its message as failed', async () => {
    const desk = await open('q_fail');
    try {
      const r = await desk.request('sales', { m: '1' });
      await desk.work(failing('boom'));
      const st = await desk.state(r.id);
      expect(st).toEqual({ status: 'failed', result: null, error: 'boom' });
    } finally {
      await desk.close();
    }
  });

  it('a value thrown by build that is not an Error is stored as String(value)', async () => {
    const desk = await open('q_fail_value');
    try {
      const r = await desk.request('sales', { m: '1' });
      await desk.work(async () => {
        throw 'oops';
      });
      const st = await desk.state(r.id);
      expect(st).toEqual({ status: 'failed', result: null, error: 'oops' });
    } finally {
      await desk.close();
    }
  });

  it('work returns null once every job has been processed', async () => {
    const desk = await open('q_drain');
    try {
      await desk.request('k', { n: '1' });
      await desk.request('k', { n: '2' });
      await desk.work(done('x'));
      await desk.work(done('x'));
      expect(await desk.work(done('x'))).toBeNull();
    } finally {
      await desk.close();
    }
  });

  it('work skips a job whose body is not readable and processes the next job', async () => {
    const q = 'q_bad_body';
    const desk = await open(q);
    try {
      await publishRaw(q, 'not json');
      const r = await desk.request('k', { n: '1' });
      expect(await desk.work(done('x'))).toBe(r.id);
    } finally {
      await desk.close();
    }
  });

  it('work skips a job for a report that was forgotten and processes the next job', async () => {
    const desk = await open('q_forgotten_job');
    const calls: Array<Record<string, string>> = [];
    try {
      const a = await desk.request('k', { n: '1' });
      await desk.forget(a.id);
      const b = await desk.request('k', { n: '2' });
      const got = await desk.work(async (_kind, params) => {
        calls.push(params);
        return 'ok';
      });
      expect(got).toBe(b.id);
      expect(calls).toEqual([{ n: '2' }]);
    } finally {
      await desk.close();
    }
  });

  it('work skips a job for an unknown report id and processes the next job', async () => {
    const q = 'q_unknown_job';
    const desk = await open(q);
    try {
      await publishRaw(q, JSON.stringify({ id: 987654321 }));
      const r = await desk.request('k', { n: '1' });
      expect(await desk.work(done('x'))).toBe(r.id);
    } finally {
      await desk.close();
    }
  });

  it('work skips a job for a report that is no longer queued', async () => {
    const q = 'q_not_queued_job';
    const desk = await open(q);
    const calls: Array<Record<string, string>> = [];
    try {
      const a = await desk.request('k', { n: '1' });
      expect(await desk.work(done('x'))).toBe(a.id);
      await publishRaw(q, JSON.stringify({ id: a.id }));
      const b = await desk.request('k', { n: '2' });
      const got = await desk.work(async (_kind, params) => {
        calls.push(params);
        return 'ok';
      });
      expect(got).toBe(b.id);
      expect(calls).toEqual([{ n: '2' }]);
    } finally {
      await desk.close();
    }
  });
});

describe('state', () => {
  it('state returns null for an unknown id', async () => {
    const desk = await open('q_state_unknown');
    try {
      expect(await desk.state(987654321)).toBeNull();
    } finally {
      await desk.close();
    }
  });

  it('state of a queued report has status queued and no result or error', async () => {
    const desk = await open('q_state_queued');
    try {
      const r = await desk.request('k', { n: '1' });
      expect(await desk.state(r.id)).toEqual({ status: 'queued', result: null, error: null });
    } finally {
      await desk.close();
    }
  });

  it('state of a failed report has status failed and the error message and no result', async () => {
    const desk = await open('q_state_failed');
    try {
      const r = await desk.request('k', { n: '1' });
      await desk.work(failing('x'));
      expect(await desk.state(r.id)).toEqual({ status: 'failed', result: null, error: 'x' });
    } finally {
      await desk.close();
    }
  });
});

describe('forget', () => {
  it('forget returns true for an existing report and the report is then unknown', async () => {
    const desk = await open('q_forget_yes');
    try {
      const r = await desk.request('k', { n: '1' });
      expect(await desk.forget(r.id)).toBe(true);
      expect(await desk.state(r.id)).toBeNull();
    } finally {
      await desk.close();
    }
  });

  it('forget returns false when the report was already forgotten', async () => {
    const desk = await open('q_forget_twice');
    try {
      const r = await desk.request('k', { n: '1' });
      expect(await desk.forget(r.id)).toBe(true);
      expect(await desk.forget(r.id)).toBe(false);
    } finally {
      await desk.close();
    }
  });

  it('forget returns false for an unknown id', async () => {
    const desk = await open('q_forget_unknown');
    try {
      expect(await desk.forget(987654321)).toBe(false);
    } finally {
      await desk.close();
    }
  });
});

describe('close', () => {
  it('close resolves once the desk has released its connections', async () => {
    const desk = await open('q_close');
    await expect(desk.close()).resolves.toBeUndefined();
  });
});
