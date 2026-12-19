import { describe, it, expect } from 'vitest';
import { UsageQuota, UnknownTenant } from './usage_quota';
import type { Usage } from './usage_quota';
import { DATABASE_URL } from './sandbox_services';

async function withQuota(fn: (q: UsageQuota) => Promise<void>): Promise<void> {
  const q = new UsageQuota(DATABASE_URL);
  await q.init();
  try {
    await fn(q);
  } finally {
    await q.close();
  }
}

describe('exports', () => {
  it('UnknownTenant is an Error subclass that can be caught as UnknownTenant', () => {
    const e = new UnknownTenant('no plan');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(UnknownTenant);
  });

  it('UsageQuota exposes init, setPlan, consume, refund, usage, top and close as functions', async () => {
    const q = new UsageQuota(DATABASE_URL);
    try {
      expect(typeof q.init).toBe('function');
      expect(typeof q.setPlan).toBe('function');
      expect(typeof q.consume).toBe('function');
      expect(typeof q.refund).toBe('function');
      expect(typeof q.usage).toBe('function');
      expect(typeof q.top).toBe('function');
      expect(typeof q.close).toBe('function');
    } finally {
      await q.close();
    }
  });

  it('a consume result has exactly the fields allowed, used and remaining', async () => {
    await withQuota(async (q) => {
      await q.setPlan('fields-3', 5);
      const u: Usage = await q.consume('fields-3', '2026-03', 1, 'f3');
      expect(Object.keys(u).sort()).toEqual(['allowed', 'remaining', 'used']);
    });
  });
});

describe('storage and schema', () => {
  it('a plan and usage written through one instance are read by another instance on the same database URL', async () => {
    const a = new UsageQuota(DATABASE_URL);
    const b = new UsageQuota(DATABASE_URL);
    try {
      await a.init();
      await a.setPlan('store-4', 10);
      const u = await a.consume('store-4', '2026-03', 2, 'req-4');
      expect(u.used).toBe(2);
      expect(await b.usage('store-4', '2026-03')).toEqual({ used: 2, remaining: 8 });
    } finally {
      await a.close();
      await b.close();
    }
  });

  it('init can be called again on an existing database without error', async () => {
    const q = new UsageQuota(DATABASE_URL);
    try {
      await q.init();
      await q.init();
      await q.setPlan('init-5', 3);
      expect(await q.usage('init-5', '2026-03')).toEqual({ used: 0, remaining: 3 });
    } finally {
      await q.close();
    }
  });
});

describe('setPlan', () => {
  it('setPlan with limit 0 is accepted and a consume of 1 is refused', async () => {
    await withQuota(async (q) => {
      await q.setPlan('pl-6', 0);
      expect(await q.consume('pl-6', '2026-03', 1, 'a')).toEqual({ allowed: false, used: 0, remaining: 0 });
    });
  });

  it('setPlan rejects a negative limit and a non-whole limit with RangeError', async () => {
    await withQuota(async (q) => {
      await expect(q.setPlan('set-7', -1)).rejects.toThrow(RangeError);
      await expect(q.setPlan('set-7', 1.5)).rejects.toThrow(RangeError);
    });
  });

  it('setPlan changes the monthly limit for later consume calls', async () => {
    await withQuota(async (q) => {
      await q.setPlan('chg-8', 5);
      await q.setPlan('chg-8', 3);
      expect(await q.consume('chg-8', '2026-03', 4, 'a')).toEqual({ allowed: false, used: 0, remaining: 3 });
      expect(await q.consume('chg-8', '2026-03', 3, 'b')).toEqual({ allowed: true, used: 3, remaining: 0 });
    });
  });

  it('lowering a plan below the used amount keeps remaining at 0 and refuses further consumes', async () => {
    await withQuota(async (q) => {
      await q.setPlan('low-9', 10);
      await q.consume('low-9', '2026-03', 8, 'a');
      await q.setPlan('low-9', 5);
      expect(await q.usage('low-9', '2026-03')).toEqual({ used: 8, remaining: 0 });
      expect(await q.consume('low-9', '2026-03', 1, 'b')).toEqual({ allowed: false, used: 8, remaining: 0 });
    });
  });
});

describe('consume', () => {
  it('a consume that stays within the limit is booked and returns allowed true with used and remaining after the call', async () => {
    await withQuota(async (q) => {
      await q.setPlan('in-10', 10);
      const u: Usage = await q.consume('in-10', '2026-03', 3, 'a');
      expect(u).toEqual({ allowed: true, used: 3, remaining: 7 });
      expect(await q.usage('in-10', '2026-03')).toEqual({ used: 3, remaining: 7 });
    });
  });

  it('a consume that brings used exactly to the limit is allowed', async () => {
    await withQuota(async (q) => {
      await q.setPlan('edge-11', 10);
      expect(await q.consume('edge-11', '2026-03', 10, 'a')).toEqual({ allowed: true, used: 10, remaining: 0 });
    });
  });

  it('a consume that would exceed the limit returns allowed false, books nothing and reports the unchanged used and remaining', async () => {
    await withQuota(async (q) => {
      await q.setPlan('over-12', 10);
      await q.consume('over-12', '2026-03', 7, 'a');
      expect(await q.consume('over-12', '2026-03', 4, 'b')).toEqual({ allowed: false, used: 7, remaining: 3 });
      expect(await q.usage('over-12', '2026-03')).toEqual({ used: 7, remaining: 3 });
    });
  });

  it('consume rejects amount 0, -1 and 1.5 with RangeError and accepts amount 1', async () => {
    await withQuota(async (q) => {
      await q.setPlan('am-13', 5);
      expect(await q.consume('am-13', '2026-03', 1, 'ok')).toEqual({ allowed: true, used: 1, remaining: 4 });
      await expect(q.consume('am-13', '2026-03', 0, 'z')).rejects.toThrow(RangeError);
      await expect(q.consume('am-13', '2026-03', -1, 'n')).rejects.toThrow(RangeError);
      await expect(q.consume('am-13', '2026-03', 1.5, 'f')).rejects.toThrow(RangeError);
    });
  });

  it('consume rejects months that do not look like YYYY-MM with a month of 01 to 12 with RangeError; 2026-01 and 2026-12 are accepted', async () => {
    await withQuota(async (q) => {
      await q.setPlan('mo-14', 5);
      const bad = ['2026-3', '2026-13', '2026-00', '26-03', '2026/03'];
      for (const m of bad) {
        await expect(q.consume('mo-14', m, 1, 'bad-' + m)).rejects.toThrow(RangeError);
      }
      expect(await q.consume('mo-14', '2026-01', 1, 'jan')).toEqual({ allowed: true, used: 1, remaining: 4 });
      expect(await q.consume('mo-14', '2026-12', 1, 'dec')).toEqual({ allowed: true, used: 1, remaining: 4 });
    });
  });

  it('every month starts at 0 used, so the same tenant gets its full limit in a new month', async () => {
    await withQuota(async (q) => {
      await q.setPlan('zero-15', 4);
      expect(await q.usage('zero-15', '2026-07')).toEqual({ used: 0, remaining: 4 });
      expect(await q.consume('zero-15', '2026-06', 4, 'a')).toEqual({ allowed: true, used: 4, remaining: 0 });
      expect(await q.consume('zero-15', '2026-07', 4, 'b')).toEqual({ allowed: true, used: 4, remaining: 0 });
    });
  });
});

describe('idempotency and refund', () => {
  it('a repeated requestId returns the same answer as its first call and books nothing', async () => {
    await withQuota(async (q) => {
      await q.setPlan('idem-16', 10);
      const first = await q.consume('idem-16', '2026-03', 3, 'req-16');
      const second = await q.consume('idem-16', '2026-03', 3, 'req-16');
      expect(first).toEqual({ allowed: true, used: 3, remaining: 7 });
      expect(second).toEqual(first);
      expect(await q.usage('idem-16', '2026-03')).toEqual({ used: 3, remaining: 7 });
    });
  });

  it('a repeated requestId returns the stored answer of its first call, not the current usage', async () => {
    await withQuota(async (q) => {
      await q.setPlan('idem-17', 10);
      await q.consume('idem-17', '2026-03', 4, 'x');
      await q.consume('idem-17', '2026-03', 6, 'y');
      expect(await q.consume('idem-17', '2026-03', 4, 'x')).toEqual({ allowed: true, used: 4, remaining: 6 });
      expect(await q.usage('idem-17', '2026-03')).toEqual({ used: 10, remaining: 0 });
    });
  });

  it('a refused requestId is not remembered, so the same requestId succeeds later when the limit allows it', async () => {
    await withQuota(async (q) => {
      await q.setPlan('ref-18', 5);
      await q.consume('ref-18', '2026-03', 4, 'a');
      expect(await q.consume('ref-18', '2026-03', 3, 'b')).toEqual({ allowed: false, used: 4, remaining: 1 });
      await q.setPlan('ref-18', 10);
      expect(await q.consume('ref-18', '2026-03', 3, 'b')).toEqual({ allowed: true, used: 7, remaining: 3 });
    });
  });

  it('the same requestId used by two different tenants is booked independently for each', async () => {
    await withQuota(async (q) => {
      await q.setPlan('id-19a', 5);
      await q.setPlan('id-19b', 5);
      expect(await q.consume('id-19a', '2026-03', 2, 'same-19')).toEqual({ allowed: true, used: 2, remaining: 3 });
      expect(await q.consume('id-19b', '2026-03', 2, 'same-19')).toEqual({ allowed: true, used: 2, remaining: 3 });
      expect(await q.usage('id-19a', '2026-03')).toEqual({ used: 2, remaining: 3 });
      expect(await q.usage('id-19b', '2026-03')).toEqual({ used: 2, remaining: 3 });
    });
  });

  it('refund returns true and reduces the month used by the amount; a second refund and an unknown requestId return false', async () => {
    await withQuota(async (q) => {
      await q.setPlan('ref-20', 10);
      await q.consume('ref-20', '2026-03', 4, 'q');
      expect(await q.refund('ref-20', 'q')).toBe(true);
      expect(await q.usage('ref-20', '2026-03')).toEqual({ used: 0, remaining: 10 });
      expect(await q.refund('ref-20', 'q')).toBe(false);
      expect(await q.refund('ref-20', 'never-20')).toBe(false);
    });
  });

  it('after a refund the requestId counts as new and is evaluated again', async () => {
    await withQuota(async (q) => {
      await q.setPlan('rf-21', 5);
      await q.consume('rf-21', '2026-03', 4, 'q');
      expect(await q.refund('rf-21', 'q')).toBe(true);
      expect(await q.consume('rf-21', '2026-03', 4, 'o')).toEqual({ allowed: true, used: 4, remaining: 1 });
      expect(await q.consume('rf-21', '2026-03', 3, 'q')).toEqual({ allowed: false, used: 4, remaining: 1 });
      expect(await q.consume('rf-21', '2026-03', 1, 'q')).toEqual({ allowed: true, used: 5, remaining: 0 });
    });
  });
});

describe('unknown tenant', () => {
  it('consume throws UnknownTenant for a tenant without a plan', async () => {
    await withQuota(async (q) => {
      await expect(q.consume('ghost-22', '2026-03', 1, 'g')).rejects.toThrow(UnknownTenant);
    });
  });

  it('usage throws UnknownTenant for a tenant without a plan', async () => {
    await withQuota(async (q) => {
      await expect(q.usage('ghost-23', '2026-03')).rejects.toThrow(UnknownTenant);
    });
  });
});

describe('usage and top', () => {
  it('usage returns used and remaining for the given month after a consume', async () => {
    await withQuota(async (q) => {
      await q.setPlan('us-24', 9);
      await q.consume('us-24', '2026-03', 4, 'a');
      expect(await q.usage('us-24', '2026-03')).toEqual({ used: 4, remaining: 5 });
    });
  });

  it('top lists only tenants with usage above 0 in the month, highest used first', async () => {
    await withQuota(async (q) => {
      await q.setPlan('tp-a', 10);
      await q.setPlan('tp-b', 10);
      await q.setPlan('tp-c', 10);
      await q.consume('tp-a', '2040-05', 5, 'a');
      await q.consume('tp-b', '2040-05', 9, 'b');
      expect(await q.top('2040-05', 10)).toEqual([
        { tenant: 'tp-b', used: 9 },
        { tenant: 'tp-a', used: 5 },
      ]);
    });
  });

  it('top orders tied tenants by plain code-unit order of their names', async () => {
    await withQuota(async (q) => {
      await q.setPlan('beta-t26', 10);
      await q.setPlan('Zed-t26', 10);
      await q.setPlan('alpha-t26', 10);
      await q.consume('beta-t26', '2040-06', 4, 'b');
      await q.consume('Zed-t26', '2040-06', 4, 'z');
      await q.consume('alpha-t26', '2040-06', 4, 'a');
      expect(await q.top('2040-06', 10)).toEqual([
        { tenant: 'Zed-t26', used: 4 },
        { tenant: 'alpha-t26', used: 4 },
        { tenant: 'beta-t26', used: 4 },
      ]);
    });
  });

  it('top returns at most n entries', async () => {
    await withQuota(async (q) => {
      await q.setPlan('n-a', 10);
      await q.setPlan('n-b', 10);
      await q.setPlan('n-c', 10);
      await q.consume('n-a', '2040-07', 3, 'a');
      await q.consume('n-b', '2040-07', 2, 'b');
      await q.consume('n-c', '2040-07', 1, 'c');
      expect(await q.top('2040-07', 2)).toEqual([
        { tenant: 'n-a', used: 3 },
        { tenant: 'n-b', used: 2 },
      ]);
    });
  });
});

describe('concurrency', () => {
  it('twenty concurrent consumes on one instance never exceed the limit', async () => {
    await withQuota(async (q) => {
      await q.setPlan('cc-28', 10);
      const results = await Promise.all(
        Array.from({ length: 20 }, (_, i) => q.consume('cc-28', '2026-03', 1, 'c28-' + i)),
      );
      expect(results.filter((r) => r.allowed).length).toBe(10);
      expect(results.filter((r) => !r.allowed).length).toBe(10);
      expect(await q.usage('cc-28', '2026-03')).toEqual({ used: 10, remaining: 0 });
    });
  });

  it('concurrent consumes from five UsageQuota instances never exceed the limit', async () => {
    const plain = new UsageQuota(DATABASE_URL);
    await plain.init();
    await plain.setPlan('cc-29', 10);
    const instances = Array.from({ length: 5 }, () => new UsageQuota(DATABASE_URL));
    try {
      const jobs: Promise<Usage>[] = [];
      instances.forEach((q, i) => {
        for (let k = 0; k < 4; k++) {
          jobs.push(q.consume('cc-29', '2026-03', 1, 'c29-' + i + '-' + k));
        }
      });
      const results = await Promise.all(jobs);
      expect(results.filter((r) => r.allowed).length).toBe(10);
      expect(await plain.usage('cc-29', '2026-03')).toEqual({ used: 10, remaining: 0 });
    } finally {
      await Promise.all(instances.map((q) => q.close()));
      await plain.close();
    }
  });

  it('concurrent consumes of one requestId from ten instances all return the same answer and book it once', async () => {
    const plain = new UsageQuota(DATABASE_URL);
    await plain.init();
    await plain.setPlan('cc-30', 10);
    const instances = Array.from({ length: 10 }, () => new UsageQuota(DATABASE_URL));
    try {
      const results = await Promise.all(
        instances.map((q) => q.consume('cc-30', '2026-03', 1, 'same-30')),
      );
      for (const r of results) {
        expect(r).toEqual({ allowed: true, used: 1, remaining: 9 });
      }
      expect(await plain.usage('cc-30', '2026-03')).toEqual({ used: 1, remaining: 9 });
    } finally {
      await Promise.all(instances.map((q) => q.close()));
      await plain.close();
    }
  });

  it('close resolves for an open UsageQuota instance', async () => {
    const q = new UsageQuota(DATABASE_URL);
    await q.init();
    await expect(q.close()).resolves.toBeUndefined();
  });
});
