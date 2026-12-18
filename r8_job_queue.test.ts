import { describe, it, expect, afterEach } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL } from './sandbox_services';
import { JobQueue, Job } from './r8_job_queue';

let counter = 0;
function newQueueName(): string {
  counter += 1;
  return 'r8-test-queue-' + counter;
}

const open: JobQueue[] = [];
function track(q: JobQueue): JobQueue {
  open.push(q);
  return q;
}

afterEach(async () => {
  while (open.length > 0) {
    const q = open.pop();
    if (q) {
      await q.stop();
    }
  }
});

async function waitUntil(cond: () => boolean, maxTicks: number = 400): Promise<void> {
  for (let i = 0; i < maxTicks; i++) {
    if (cond()) {
      return;
    }
    await new Promise<void>((resolve) => setTimeout(resolve, 25));
  }
}

function job(id: string): Job {
  return { id: id, payload: 'payload-' + id };
}

describe('r8 job queue', () => {
  it('Job arayüzü id ve payload alanlarını taşır; payload ğüş gibi karakterlerle aynen iletilir', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    await producer.enqueue({ id: 'j1', payload: 'merhaba ğüş' });
    const got: Job[] = [];
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async (j) => {
      got.push(j);
    });
    await waitUntil(() => got.length === 1);
    expect(got).toEqual([{ id: 'j1', payload: 'merhaba ğüş' }]);
  });

  it('enqueue ve stop, startWorker Promise<void> döndürür (çözülünce değer undefined)', async () => {
    const name = newQueueName();
    const q = new JobQueue(AMQP_URL, name);
    await expect(q.enqueue(job('j1'))).resolves.toBeUndefined();
    const got: Job[] = [];
    const consumer = track(new JobQueue(AMQP_URL, name));
    await expect(
      consumer.startWorker(async (j) => {
        got.push(j);
      })
    ).resolves.toBeUndefined();
    await waitUntil(() => got.length === 1);
    expect(got.map((j) => j.id)).toEqual(['j1']);
    await expect(q.stop()).resolves.toBeUndefined();
  });

  it('hiçbir işçi çalışmıyorken eklenen iş kaybolmaz ve aynı kuyruk adıyla başka bir örnekteki işçi onu alır', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    await producer.enqueue({ id: 'j1', payload: 'merhaba' });
    const got: Job[] = [];
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async (j) => {
      got.push(j);
    });
    await waitUntil(() => got.length === 1);
    expect(got).toEqual([{ id: 'j1', payload: 'merhaba' }]);
  });

  it('işçi işleri kuyruğa eklenme sırasıyla işler (j1..j5 sırası)', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    for (const id of ['j1', 'j2', 'j3', 'j4', 'j5']) {
      await producer.enqueue(job(id));
    }
    const order: string[] = [];
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async (j) => {
      order.push(j.id);
    });
    await waitUntil(() => order.length === 5);
    expect(order).toEqual(['j1', 'j2', 'j3', 'j4', 'j5']);
  });

  it('işçi işleri birer birer işler: handler çalışırken en fazla bir iş aktif olur ve beş iş de işlenir', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    for (let i = 1; i <= 5; i++) {
      await producer.enqueue(job('j' + i));
    }
    let active = 0;
    let maxActive = 0;
    let done = 0;
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async () => {
      active += 1;
      if (active > maxActive) {
        maxActive = active;
      }
      await new Promise<void>((resolve) => setTimeout(resolve, 20));
      active -= 1;
      done += 1;
    });
    await waitUntil(() => done === 5);
    expect(done).toBe(5);
    expect(maxActive).toBe(1);
  });

  it('handler başarıyla tamamladığı her iş tam olarak bir kez işlenir ve tekrar teslim edilmez', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    await producer.enqueue(job('j1'));
    const calls: string[] = [];
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async (j) => {
      calls.push(j.id);
    });
    await waitUntil(() => calls.length >= 1);
    await new Promise<void>((resolve) => setTimeout(resolve, 300));
    expect(calls).toEqual(['j1']);
  });

  it('handler hata fırlatırsa iş tekrar teslim edilir ve başarısız iş bekleyen sonraki işlerden önce yeniden işlenir', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    await producer.enqueue(job('a'));
    await producer.enqueue(job('b'));
    const calls: string[] = [];
    let failedOnce = false;
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async (j) => {
      calls.push(j.id);
      if (j.id === 'a' && !failedOnce) {
        failedOnce = true;
        throw new Error('boom');
      }
    });
    await waitUntil(() => calls.length >= 3);
    expect(calls).toEqual(['a', 'a', 'b']);
  });

  it('handler iki kez hata verirse iş başarılı olana kadar her seferinde tekrar teslim edilir', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    await producer.enqueue(job('a'));
    await producer.enqueue(job('b'));
    const calls: string[] = [];
    let failures = 0;
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async (j) => {
      calls.push(j.id);
      if (j.id === 'a' && failures < 2) {
        failures += 1;
        throw new Error('boom');
      }
    });
    await waitUntil(() => calls.length >= 4);
    expect(calls).toEqual(['a', 'a', 'a', 'b']);
  });

  it('stop() sonrası aynı örneğe enqueue çağrısı bir Error ile reddedilir', async () => {
    const name = newQueueName();
    const q = new JobQueue(AMQP_URL, name);
    await q.enqueue(job('x'));
    await q.stop();
    await expect(q.enqueue(job('y'))).rejects.toBeInstanceOf(Error);
  });

  it('stop() sonrası reddedilen iş saklanmaz; sonradan eklenen işler sırayla başka bir örnekteki işçiye ulaşır', async () => {
    const name = newQueueName();
    const first = new JobQueue(AMQP_URL, name);
    await first.enqueue(job('a'));
    await first.stop();
    await expect(first.enqueue(job('b'))).rejects.toBeInstanceOf(Error);
    const other = track(new JobQueue(AMQP_URL, name));
    await other.enqueue(job('c'));
    const got: string[] = [];
    const consumer = track(new JobQueue(AMQP_URL, name));
    await consumer.startWorker(async (j) => {
      got.push(j.id);
    });
    await waitUntil(() => got.length >= 2);
    expect(got).toEqual(['a', 'c']);
  });

  it('kuyruk kalıcı (durable) olarak tanımlanır: enqueue sonrası durable değeri false olan bir assertQueue reddedilir', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    await producer.enqueue(job('j1'));
    const conn = await amqp.connect(AMQP_URL);
    try {
      const ch = await conn.createChannel();
      await expect(ch.assertQueue(name, { durable: false })).rejects.toBeInstanceOf(Error);
    } finally {
      await conn.close();
    }
  });

  it('enqueue edilen mesaj kalıcı (persistent, deliveryMode 2) olarak yazılır', async () => {
    const name = newQueueName();
    const producer = track(new JobQueue(AMQP_URL, name));
    await producer.enqueue(job('j1'));
    const conn = await amqp.connect(AMQP_URL);
    try {
      const ch = await conn.createChannel();
      const msg = await ch.get(name, { noAck: true });
      expect(msg).not.toBe(false);
      if (msg === false) {
        return;
      }
      expect(msg.properties.deliveryMode).toBe(2);
    } finally {
      await conn.close();
    }
  });
});
