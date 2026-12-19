import { describe, it, expect } from 'vitest';
import amqp from 'amqplib';
import { AMQP_URL, DATABASE_URL } from './sandbox_services';
import { SensorIngest, Reading, DrainReport } from './sensor_ingest';

const D = '2026-03-09';

function rd(id: string, sensor: string, day: string, value: number): Reading {
  return { id, sensor, day, value };
}

function qn(tag: string): string {
  return 'suite_' + tag;
}

async function publish(queue: string, bodies: unknown[]): Promise<void> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createChannel();
    await ch.assertQueue(queue, { durable: true });
    for (const b of bodies) {
      const text = typeof b === 'string' ? b : JSON.stringify(b);
      ch.sendToQueue(queue, Buffer.from(text, 'utf8'), { persistent: true });
    }
    await ch.close();
  } finally {
    await conn.close();
  }
}

async function readQueue(queue: string): Promise<string[]> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createChannel();
    const out: string[] = [];
    for (;;) {
      const m = await ch.get(queue, { noAck: true });
      if (m === false) break;
      out.push(m.content.toString('utf8'));
    }
    await ch.close();
    return out;
  } finally {
    await conn.close();
  }
}

async function pending(queue: string): Promise<number> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createChannel();
    const info = await ch.checkQueue(queue);
    await ch.close();
    return info.messageCount;
  } finally {
    await conn.close();
  }
}

async function exists(queue: string): Promise<boolean> {
  const conn = await amqp.connect(AMQP_URL);
  try {
    const ch = await conn.createChannel();
    try {
      await ch.checkQueue(queue);
      return true;
    } catch {
      return false;
    }
  } finally {
    await conn.close();
  }
}

async function withIngest<T>(queue: string, fn: (s: SensorIngest) => Promise<T>): Promise<T> {
  const s = new SensorIngest(DATABASE_URL, AMQP_URL, queue);
  await s.init();
  try {
    return await fn(s);
  } finally {
    await s.close();
  }
}

describe('kurulum', () => {
  it('init giriş kuyruğunu ve <kuyruk>.rejected kuyruğunu hazırlar', async () => {
    const q = qn('init1');
    await withIngest(q, async () => {
      expect(await exists(q)).toBe(true);
      expect(await exists(q + '.rejected')).toBe(true);
    });
  });

  it('init tekrar çağrılabilir ve kaydedilmiş ölçümleri değiştirmez', async () => {
    const q = qn('init2');
    await withIngest(q, async (s) => {
      await publish(q, [rd('i1', 'a', D, 7)]);
      const rep: DrainReport = await s.drain();
      expect(rep).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
      await s.init();
      expect(await s.daily('a', D)).toEqual({ count: 1, min: 7, max: 7, avg: 7 });
    });
  });

  it('farklı kuyruk adları aynı veritabanında bağımsızdır: ölçüm ve yinelenme kuyruk başına ayrıdır', async () => {
    const qa = qn('indep_a');
    const qb = qn('indep_b');
    await withIngest(qa, async (sa) => {
      await withIngest(qb, async (sb) => {
        await publish(qa, [rd('same', 'a', D, 10)]);
        expect(await sa.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
        await publish(qb, [rd('same', 'a', D, 20)]);
        expect(await sb.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
        expect(await sa.daily('a', D)).toEqual({ count: 1, min: 10, max: 10, avg: 10 });
        expect(await sb.daily('a', D)).toEqual({ count: 1, min: 20, max: 20, avg: 20 });
      });
    });
  });

  it('farklı kuyruk adlarında aralıklar birbirini etkilemez', async () => {
    const qa = qn('rng_indep_a');
    const qb = qn('rng_indep_b');
    await withIngest(qa, async (sa) => {
      await withIngest(qb, async (sb) => {
        await sa.setRange('a', 0, 10);
        await publish(qb, [rd('x1', 'a', D, 50)]);
        expect(await sb.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
        await publish(qa, [rd('x2', 'a', D, 50)]);
        expect(await sa.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 1 });
      });
    });
  });
});

describe('aralıklar', () => {
  it('setRange min > max ise RangeError fırlatır', async () => {
    await withIngest(qn('range_err'), async (s) => {
      await expect(s.setRange('a', 5, 1)).rejects.toThrow(RangeError);
    });
  });

  it('min = max aralığı yalnızca o değeri kabul eder', async () => {
    const q = qn('range_eq');
    await withIngest(q, async (s) => {
      await s.setRange('a', 5, 5);
      await publish(q, [rd('e1', 'a', D, 5), rd('e2', 'a', D, 5.5), rd('e3', 'a', D, 4.9)]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 2 });
      expect(await s.daily('a', D)).toEqual({ count: 1, min: 5, max: 5, avg: 5 });
    });
  });

  it('aralık uçları dahildir: min ve max kabul edilir, uçların dışındaki değerler reddedilir', async () => {
    const q = qn('range_edges');
    await withIngest(q, async (s) => {
      await s.setRange('a', 10, 20);
      await publish(q, [rd('b1', 'a', D, 10), rd('b2', 'a', D, 20), rd('b3', 'a', D, 9.99), rd('b4', 'a', D, 20.01)]);
      expect(await s.drain()).toEqual({ stored: 2, duplicates: 0, rejected: 2 });
      expect(await s.daily('a', D)).toEqual({ count: 2, min: 10, max: 20, avg: 15 });
    });
  });

  it('aralığı olmayan sensörde her değer kabul edilir', async () => {
    const q = qn('no_range');
    await withIngest(q, async (s) => {
      await publish(q, [rd('n1', 'a', D, -1000000), rd('n2', 'a', D, 1000000000)]);
      expect(await s.drain()).toEqual({ stored: 2, duplicates: 0, rejected: 0 });
    });
  });

  it('ikinci setRange aynı sensörün önceki aralığını tamamen değiştirir', async () => {
    const q = qn('range_replace');
    await withIngest(q, async (s) => {
      await s.setRange('a', 0, 10);
      await s.setRange('a', 100, 200);
      await publish(q, [rd('r1', 'a', D, 5), rd('r2', 'a', D, 150)]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 1 });
    });
  });

  it('bir sensörün aralığı başka bir sensörün ölçümlerini etkilemez', async () => {
    const q = qn('range_other');
    await withIngest(q, async (s) => {
      await s.setRange('a', 0, 10);
      await publish(q, [rd('o1', 'a', D, 50), rd('o2', 'b', D, 50)]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 1 });
    });
  });
});

describe('geçerlilik', () => {
  it('id boş metin ya da metin değilse ölçüm reddedilir', async () => {
    const q = qn('val_id');
    await withIngest(q, async (s) => {
      await publish(q, [{ id: '', sensor: 'a', day: D, value: 1 }, { id: 5, sensor: 'a', day: D, value: 1 }]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 2 });
    });
  });

  it('sensor boş metin ya da metin değilse ölçüm reddedilir', async () => {
    const q = qn('val_sensor');
    await withIngest(q, async (s) => {
      await publish(q, [{ id: 'a1', sensor: '', day: D, value: 1 }, { id: 'a2', sensor: 7, day: D, value: 1 }]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 2 });
    });
  });

  it('day YYYY-MM-DD biçiminde değilse ölçüm reddedilir', async () => {
    const q = qn('val_format');
    await withIngest(q, async (s) => {
      await publish(q, [
        { id: 'f1', sensor: 'a', day: '2026-3-9', value: 1 },
        { id: 'f2', sensor: 'a', day: '09-03-2026', value: 1 },
        { id: 'f3', sensor: 'a', day: '2026/03/09', value: 1 },
        { id: 'f4', sensor: 'a', day: '2026-03-09T00:00', value: 1 },
      ]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 4 });
    });
  });

  it('day gerçek bir takvim günü değilse ölçüm reddedilir; 2024-02-29 kabul edilir', async () => {
    const q = qn('val_calendar');
    await withIngest(q, async (s) => {
      await publish(q, [
        { id: 'c1', sensor: 'a', day: '2026-02-30', value: 1 },
        { id: 'c2', sensor: 'a', day: '2026-13-01', value: 1 },
        { id: 'c3', sensor: 'a', day: '2026-00-10', value: 1 },
        { id: 'c4', sensor: 'a', day: '2025-02-29', value: 1 },
        { id: 'c5', sensor: 'a', day: '2024-02-29', value: 3 },
      ]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 4 });
      expect(await s.daily('a', '2024-02-29')).toEqual({ count: 1, min: 3, max: 3, avg: 3 });
    });
  });

  it('value sayı değilse (metin, null, eksik) ölçüm reddedilir', async () => {
    const q = qn('val_value');
    await withIngest(q, async (s) => {
      await publish(q, [
        { id: 'v1', sensor: 'a', day: D, value: '12' },
        { id: 'v2', sensor: 'a', day: D, value: null },
        { id: 'v3', sensor: 'a', day: D },
      ]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 3 });
    });
  });

  it('bozuk JSON ve JSON nesnesi olmayan içerik reddedilir', async () => {
    const q = qn('val_json');
    await withIngest(q, async (s) => {
      await publish(q, ['not json{', '[1,2]', '"text"', 'null']);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 4 });
    });
  });

  it('fazladan alanlar yok sayılır ve ölçüm kaydedilir', async () => {
    const q = qn('val_extra');
    await withIngest(q, async (s) => {
      await publish(q, [{ id: 'x1', sensor: 'a', day: D, value: 4, unit: 'C', note: { k: 1 } }]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
      expect(await s.daily('a', D)).toEqual({ count: 1, min: 4, max: 4, avg: 4 });
    });
  });

  it('reddedilen mesajın içeriği aynen <kuyruk>.rejected kuyruğuna gider', async () => {
    const q = qn('val_keep');
    const raw1 = '{ "id" : "raw1", "sensor":"a", "day":"2026-3-9", "value": 1 }';
    const raw2 = 'garbage';
    await withIngest(q, async (s) => {
      await publish(q, [raw1, raw2]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 2 });
      expect(await readQueue(q + '.rejected')).toEqual([raw1, raw2]);
    });
  });
});

describe('drain', () => {
  it('boş kuyrukta drain { stored: 0, duplicates: 0, rejected: 0 } döndürür', async () => {
    await withIngest(qn('drain_empty'), async (s) => {
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 0 });
    });
  });

  it('drain stored, duplicates ve rejected sayılarını doğru verir', async () => {
    const q = qn('drain_counts');
    await withIngest(q, async (s) => {
      await publish(q, [rd('k1', 'a', D, 10), rd('k2', 'a', D, 20), rd('k1', 'a', D, 99), { id: 'k3', sensor: 'a', day: 'bad', value: 1 }]);
      expect(await s.drain()).toEqual({ stored: 2, duplicates: 1, rejected: 1 });
    });
  });

  it('daha önce kaydedilmiş id yinelenme sayılır ve yeniden kaydedilmez', async () => {
    const q = qn('drain_dup');
    await withIngest(q, async (s) => {
      await publish(q, [rd('d1', 'a', D, 10)]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
      await publish(q, [rd('d1', 'a', D, 99)]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 1, rejected: 0 });
      expect(await s.daily('a', D)).toEqual({ count: 1, min: 10, max: 10, avg: 10 });
    });
  });

  it('kaydedilmiş id nin yeni mesajı aralık dışındaysa rejected sayılır, duplicates sayılmaz', async () => {
    const q = qn('drain_q1');
    await withIngest(q, async (s) => {
      await publish(q, [rd('k', 'a', D, 5)]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
      await s.setRange('a', 0, 10);
      await publish(q, [rd('k', 'a', D, 50)]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 1 });
      await publish(q, [{ id: 'k', sensor: 'a', day: 'bad', value: 5 }]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 1 });
      expect(await s.daily('a', D)).toEqual({ count: 1, min: 5, max: 5, avg: 5 });
    });
  });

  it('reddedilen mesajın id si kaydedilmiş sayılmaz; aynı id geçerli gelirse kaydedilir', async () => {
    const q = qn('drain_r12');
    await withIngest(q, async (s) => {
      await publish(q, [{ id: 'x', sensor: 'a', day: 'bad', value: 1 }]);
      expect(await s.drain()).toEqual({ stored: 0, duplicates: 0, rejected: 1 });
      await publish(q, [rd('x', 'a', D, 1)]);
      expect(await s.drain()).toEqual({ stored: 1, duplicates: 0, rejected: 0 });
    });
  });

  it('drain sonrası giriş kuyruğunda bekleyen mesaj kalmaz', async () => {
    const q = qn('drain_pending');
    await withIngest(q, async (s) => {
      await publish(q, [rd('p1', 'a', D, 1), 'broken', rd('p2', 'a', D, 2)]);
      await s.drain();
      expect(await pending(q)).toBe(0);
    });
  });

  it('aynı anda çalışan üç örnek her ölçümü tam bir kez kaydeder', async () => {
    const q = qn('drain_concurrent');
    const instances = [
      new SensorIngest(DATABASE_URL, AMQP_URL, q),
      new SensorIngest(DATABASE_URL, AMQP_URL, q),
      new SensorIngest(DATABASE_URL, AMQP_URL, q),
    ];
    try {
      for (const s of instances) {
        await s.init();
      }
      const bodies: Reading[] = [];
      for (let i = 0; i < 40; i++) {
        bodies.push(rd('c' + i, 'a', D, i));
      }
      await publish(q, [...bodies, ...bodies]);
      const reports = await Promise.all(instances.map((s) => s.drain()));
      const stored = reports.reduce((n, r) => n + r.stored, 0);
      const duplicates = reports.reduce((n, r) => n + r.duplicates, 0);
      const rejected = reports.reduce((n, r) => n + r.rejected, 0);
      expect(stored).toBe(40);
      expect(duplicates).toBe(40);
      expect(rejected).toBe(0);
      expect(await instances[0].daily('a', D)).toEqual({ count: 40, min: 0, max: 39, avg: 19.5 });
    } finally {
      for (const s of instances) {
        await s.close();
      }
    }
  });
});

describe('özet ve günler', () => {
  it('daily örnekteki gibi count 2, min 10, max 20, avg 15 döndürür', async () => {
    const q = qn('daily_example');
    await withIngest(q, async (s) => {
      await publish(q, [rd('e1', 'a', D, 10), rd('e2', 'a', D, 20)]);
      await s.drain();
      expect(await s.daily('a', D)).toEqual({ count: 2, min: 10, max: 20, avg: 15 });
    });
  });

  it('daily o günde ölçüm yoksa null döndürür', async () => {
    const q = qn('daily_null');
    await withIngest(q, async (s) => {
      await publish(q, [rd('n1', 'a', D, 10)]);
      await s.drain();
      expect(await s.daily('a', '2026-03-08')).toBeNull();
    });
  });

  it('daily yalnız o sensörün o günkü ölçümlerini özetler', async () => {
    const q = qn('daily_scope');
    await withIngest(q, async (s) => {
      await publish(q, [rd('s1', 'a', D, 10), rd('s2', 'b', D, 100), rd('s3', 'a', '2026-03-10', 1000)]);
      await s.drain();
      expect(await s.daily('a', D)).toEqual({ count: 1, min: 10, max: 10, avg: 10 });
    });
  });

  it('days ölçümü olan günleri tekrarsız ve eskiden yeniye döndürür', async () => {
    const q = qn('days_order');
    await withIngest(q, async (s) => {
      await publish(q, [
        rd('y1', 'a', '2026-03-10', 1),
        rd('y2', 'a', '2026-03-09', 1),
        rd('y3', 'a', '2026-03-09', 2),
        rd('y4', 'a', '2026-01-05', 1),
        rd('y5', 'b', '2026-02-01', 1),
      ]);
      await s.drain();
      expect(await s.days('a')).toEqual(['2026-01-05', '2026-03-09', '2026-03-10']);
    });
  });

  it('days ölçümü olmayan sensör için boş dizi döndürür', async () => {
    await withIngest(qn('days_empty'), async (s) => {
      expect(await s.days('nobody')).toEqual([]);
    });
  });

  it('close hatasız tamamlanır', async () => {
    const s = new SensorIngest(DATABASE_URL, AMQP_URL, qn('close_1'));
    await s.init();
    await expect(s.close()).resolves.toBeUndefined();
  });
});
