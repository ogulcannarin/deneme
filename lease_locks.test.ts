import { describe, it, expect, beforeAll, afterAll } from 'vitest';
import { LeaseLocks } from './lease_locks';
import { DATABASE_URL } from './sandbox_services';

let seq = 0;
const fresh = (): string => {
  seq += 1;
  return 'is-' + seq;
};

let locks: LeaseLocks;

beforeAll(async () => {
  locks = new LeaseLocks(DATABASE_URL);
  await locks.init();
});

afterAll(async () => {
  await locks.close();
});

describe('init', () => {
  it('init birden fazla kez çağrılabilir ve sonraki alış normal çalışır', async () => {
    const other = new LeaseLocks(DATABASE_URL);
    try {
      await other.init();
      await other.init();
      const got = await other.acquire(fresh(), 'A', 1000, 0);
      expect(got?.token).toBe(1);
    } finally {
      await other.close();
    }
  });
});

describe('acquire', () => {
  it('boş bir kilit ilk jetonla ve expiresAt = now + ttl ile verilir', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 5000)).toEqual({ token: 1, expiresAt: 6000 });
  });

  it('alış now argümanına göre değerlendirilir: büyük now değerinde de expiresAt = now + ttl', async () => {
    const n = fresh();
    const now = 1000000000000;
    expect(await locks.acquire(n, 'A', 500, now)).toEqual({ token: 1, expiresAt: now + 500 });
    expect(await locks.holder(n, now + 499)).toEqual({ owner: 'A', token: 1, expiresAt: now + 500 });
  });

  it('geçerli bir kilit başka sahibe null döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.acquire(n, 'B', 1000, 500)).toBeNull();
  });

  it('geçerli bir kilit aynı sahibe de null döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.acquire(n, 'A', 1000, 500)).toBeNull();
  });

  it('now expiresAt - 1 iken kilit alınamaz', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.acquire(n, 'B', 1000, 999)).toBeNull();
  });

  it('now tam expiresAt iken süresi dolmuş kilit yeni sahibe verilir', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).toEqual({ token: 1, expiresAt: 1000 });
    expect(await locks.acquire(n, 'B', 1000, 1000)).toEqual({ token: 2, expiresAt: 2000 });
  });

  it('bırakılmış kilit yeni sahibe verilir ve jeton bir artar', async () => {
    const n = fresh();
    const first = await locks.acquire(n, 'A', 1000, 0);
    expect(first?.token).toBe(1);
    expect(await locks.release(n, 1)).toBe(true);
    expect(await locks.acquire(n, 'B', 1000, 0)).toEqual({ token: 2, expiresAt: 1000 });
  });

  it('her başarılı alış bir önceki jetonun 1 fazlasını alır', async () => {
    const n = fresh();
    expect((await locks.acquire(n, 'A', 100, 0))?.token).toBe(1);
    expect((await locks.acquire(n, 'B', 100, 100))?.token).toBe(2);
    expect((await locks.acquire(n, 'C', 100, 200))?.token).toBe(3);
  });

  it('aynı ad için eşzamanlı alışların tam biri başarılı olur', async () => {
    const n = fresh();
    const others: LeaseLocks[] = [];
    for (let i = 0; i < 5; i++) {
      others.push(new LeaseLocks(DATABASE_URL));
    }
    try {
      const results = await Promise.all(others.map((l, i) => l.acquire(n, 'owner' + i, 1000, 0)));
      const won = results.filter((r) => r !== null);
      expect(won.length).toBe(1);
      expect(won[0]?.token).toBe(1);
    } finally {
      await Promise.all(others.map((l) => l.close()));
    }
  });

  it('ttl 0, negatif ya da tam sayı olmayan değer RangeError fırlatır', async () => {
    const n = fresh();
    await expect(locks.acquire(n, 'A', 0, 0)).rejects.toThrow(RangeError);
    await expect(locks.acquire(n, 'A', -1, 0)).rejects.toThrow(RangeError);
    await expect(locks.acquire(n, 'A', 1.5, 0)).rejects.toThrow(RangeError);
  });

  it('ttl tam 1 kabul edilir ve expiresAt = now + 1 olur', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1, 10)).toEqual({ token: 1, expiresAt: 11 });
  });
});

describe('renew', () => {
  it('geçerli jetonla ve süre dolmadan renew now + ttl döndürür ve holder bunu yansıtır', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.renew(n, 1, 500, 600)).toBe(1100);
    expect(await locks.holder(n, 1000)).toEqual({ owner: 'A', token: 1, expiresAt: 1100 });
  });

  it('güncel olmayan jetonla renew null döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.renew(n, 2, 1000, 500)).toBeNull();
  });

  it('now tam expiresAt iken renew null döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.renew(n, 1, 1000, 1000)).toBeNull();
  });

  it('now expiresAt - 1 iken renew başarılı olur', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.renew(n, 1, 1000, 999)).toBe(1999);
  });

  it('kilit devredildikten sonra eski jetonla renew null döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect((await locks.acquire(n, 'B', 1000, 1000))?.token).toBe(2);
    expect(await locks.renew(n, 1, 1000, 1500)).toBeNull();
  });

  it('bırakılmış kilit renew ile yenilenmez', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.release(n, 1)).toBe(true);
    expect(await locks.renew(n, 1, 1000, 10)).toBeNull();
  });

  it('renew ttl 0 ya da tam sayı olmayan değer için RangeError fırlatır', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    await expect(locks.renew(n, 1, 0, 10)).rejects.toThrow(RangeError);
    await expect(locks.renew(n, 1, 2.5, 10)).rejects.toThrow(RangeError);
  });
});

describe('release', () => {
  it('güncel jetonla release true döner ve kilit hemen boşalır', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.release(n, 1)).toBe(true);
    expect(await locks.holder(n, 1)).toBeNull();
  });

  it('bırakılan kilit başka sahibe hemen verilir', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.release(n, 1)).toBe(true);
    expect((await locks.acquire(n, 'B', 1000, 1))?.token).toBe(2);
  });

  it('güncel olmayan jetonla release false döner ve kilit değişmez', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.release(n, 2)).toBe(false);
    expect((await locks.holder(n, 0))?.owner).toBe('A');
  });

  it('aynı kilit ikinci kez bırakılırsa false döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.release(n, 1)).toBe(true);
    expect(await locks.release(n, 1)).toBe(false);
  });

  it('süresi dolmuş ama bırakılmamış kilit güncel jetonla release edilebilir ve true döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 100, 0)).not.toBeNull();
    expect(await locks.holder(n, 5000)).toBeNull();
    expect(await locks.release(n, 1)).toBe(true);
  });
});

describe('holder', () => {
  it('geçerli kilidin sahibini, jetonunu ve expiresAt değerini döndürür', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.holder(n, 999)).toEqual({ owner: 'A', token: 1, expiresAt: 1000 });
  });

  it('now tam expiresAt iken holder null döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.holder(n, 1000)).toBeNull();
  });

  it('hiç alınmamış bir ad için holder null döner', async () => {
    expect(await locks.holder(fresh(), 0)).toBeNull();
  });

  it('bırakılmış kilit için holder null döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.release(n, 1)).toBe(true);
    expect(await locks.holder(n, 1)).toBeNull();
  });
});

describe('write ve read', () => {
  it('hiç yazılmamış ad için ve yalnız alınmış kilitte read null döner', async () => {
    const n = fresh();
    expect(await locks.read(n)).toBeNull();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.read(n)).toBeNull();
  });

  it('güncel jetonla write true döner ve read yazılan değeri verir', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.write(n, 1, 'v1')).toBe(true);
    expect(await locks.read(n)).toBe('v1');
  });

  it('son yazılan değer önceki değerin yerini alır', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.write(n, 1, 'v1')).toBe(true);
    expect(await locks.write(n, 1, 'v2')).toBe(true);
    expect(await locks.read(n)).toBe('v2');
  });

  it('eski jetonla write false döner ve değer değişmez', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 100, 0)).not.toBeNull();
    expect((await locks.acquire(n, 'B', 100, 200))?.token).toBe(2);
    expect(await locks.write(n, 2, 'new')).toBe(true);
    expect(await locks.write(n, 1, 'old')).toBe(false);
    expect(await locks.read(n)).toBe('new');
  });

  it('hiç verilmemiş bir jetonla write false döner ve değer değişmez', async () => {
    const n = fresh();
    expect(await locks.write(n, 1, 'x')).toBe(false);
    expect(await locks.read(n)).toBeNull();
    const m = fresh();
    expect(await locks.acquire(m, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.write(m, 2, 'x')).toBe(false);
    expect(await locks.read(m)).toBeNull();
  });

  it('kilit süresi dolduktan sonra en son jetonla write true döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 100, 0)).not.toBeNull();
    expect(await locks.holder(n, 500)).toBeNull();
    expect(await locks.write(n, 1, 'late')).toBe(true);
    expect(await locks.read(n)).toBe('late');
  });

  it('bırakılmış kilidin en son jetonuyla write true döner', async () => {
    const n = fresh();
    expect(await locks.acquire(n, 'A', 1000, 0)).not.toBeNull();
    expect(await locks.release(n, 1)).toBe(true);
    expect(await locks.write(n, 1, 'rel')).toBe(true);
    expect(await locks.read(n)).toBe('rel');
  });
});
