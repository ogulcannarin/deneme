import { describe, it, expect } from 'vitest';
import pg from 'pg';
import { DATABASE_URL } from './sandbox_services';
import { createHold, confirmPayment, releaseExpired, seatStatus } from './seat_reservation';

let counter = 0;
let baseDay = 0;
function newShow(): string {
  counter += 1;
  return `show-${counter}`;
}
// Each test gets its own clock. Bases move backwards by two days per test, so holds
// made by earlier tests never expire before a later test's times (releaseExpired is global).
function clock(): (s: number) => Date {
  baseDay += 1;
  const t0 = Date.UTC(2090, 0, 1) - baseDay * 2 * 86400000;
  return (s: number) => new Date(t0 + s * 1000);
}
async function withPool<T>(fn: (db: pg.Pool) => Promise<T>): Promise<T> {
  const db = new pg.Pool({ connectionString: DATABASE_URL });
  try {
    return await fn(db);
  } finally {
    await db.end();
  }
}

it('createHold tek koltuk için boş olmayan bir holdId ve now + ttlSeconds saniye değerinde expiresAt döndürür', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    const h = await createHold(db, s, ['A1'], 'alice', 120, at(0));
    expect(typeof h.holdId).toBe('string');
    expect(h.holdId.length).toBeGreaterThan(0);
    expect(h.expiresAt.getTime()).toBe(at(120).getTime());
  });
});

it('createHold ile tutulan koltuklar seatStatus ile held olarak görünür', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['A1', 'A2'], 'alice', 60, at(0));
    expect(await seatStatus(db, s, ['A1', 'A2', 'A3'], at(1))).toEqual({ A1: 'held', A2: 'held', A3: 'free' });
  });
});

it('createHold birden fazla koltuğu tek çağrıda tutar ve hepsi held olur', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['C1', 'C2', 'C3'], 'alice', 60, at(0));
    expect(await seatStatus(db, s, ['C1', 'C2', 'C3'], at(1))).toEqual({ C1: 'held', C2: 'held', C3: 'held' });
  });
});

it('başka alıcının tuttuğu koltuğu içeren createHold Error fırlatır ve aynı istekteki boş koltuklar tutulmaz', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['B1'], 'alice', 60, at(0));
    await expect(createHold(db, s, ['B1', 'B2'], 'bob', 60, at(1))).rejects.toBeInstanceOf(Error);
    expect(await seatStatus(db, s, ['B2'], at(2))).toEqual({ B2: 'free' });
  });
});

it('satılmış bir koltuğu içeren createHold Error fırlatır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    const h = await createHold(db, s, ['D1'], 'alice', 60, at(0));
    await confirmPayment(db, h.holdId, at(1));
    await expect(createHold(db, s, ['D1'], 'bob', 60, at(2))).rejects.toBeInstanceOf(Error);
    expect(await seatStatus(db, s, ['D1'], at(3))).toEqual({ D1: 'sold' });
  });
});

it('createHold hata mesajı çakışan koltuk id’sini içerir', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['B1'], 'alice', 60, at(0));
    await expect(createHold(db, s, ['B1', 'B2'], 'bob', 60, at(1))).rejects.toThrow(/B1/);
  });
});

it('boş seatIds ile createHold Error fırlatır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await expect(createHold(db, s, [], 'alice', 60, at(0))).rejects.toBeInstanceOf(Error);
  });
});

it('ttlSeconds sıfır veya negatifken createHold Error fırlatır ve hiçbir koltuk tutulmaz', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await expect(createHold(db, s, ['A1'], 'alice', 0, at(0))).rejects.toBeInstanceOf(Error);
    await expect(createHold(db, s, ['A1'], 'alice', -1, at(0))).rejects.toBeInstanceOf(Error);
    expect(await seatStatus(db, s, ['A1'], at(1))).toEqual({ A1: 'free' });
  });
});

it('ttlSeconds 1 kabul edilir ve expiresAt now + 1 saniyedir', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    const h = await createHold(db, s, ['A1'], 'alice', 1, at(0));
    expect(h.expiresAt.getTime()).toBe(at(1).getTime());
  });
});

it('süresi dolmuş bir tutumun koltukları yeni createHold ile tekrar tutulabilir', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['E1'], 'alice', 10, at(0));
    const h2 = await createHold(db, s, ['E1'], 'bob', 60, at(10));
    expect(h2.expiresAt.getTime()).toBe(at(70).getTime());
    expect(await seatStatus(db, s, ['E1'], at(11))).toEqual({ E1: 'held' });
  });
});

it('süresi dolmuş bir tutumun koltukları seatStatus ile free görünür', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['F1', 'F2'], 'alice', 10, at(0));
    expect(await seatStatus(db, s, ['F1', 'F2'], at(30))).toEqual({ F1: 'free', F2: 'free' });
  });
});

it('bir tutum expiresAt anından önce held, expiresAt anında free sayılır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['G1'], 'alice', 120, at(0));
    expect(await seatStatus(db, s, ['G1'], at(119))).toEqual({ G1: 'held' });
    expect(await seatStatus(db, s, ['G1'], at(120))).toEqual({ G1: 'free' });
  });
});

it('süre dolmadan onaylanan ödeme koltukları sold yapar ve ilerleyen zamanda da sold kalır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    const h = await createHold(db, s, ['H1', 'H2'], 'alice', 30, at(0));
    await confirmPayment(db, h.holdId, at(10));
    expect(await seatStatus(db, s, ['H1', 'H2'], at(10000))).toEqual({ H1: 'sold', H2: 'sold' });
  });
});

it('süresi dolmuş bir tutumun ödemesi Error fırlatır ve koltuklar free kalır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    const h = await createHold(db, s, ['I1'], 'alice', 30, at(0));
    await expect(confirmPayment(db, h.holdId, at(30))).rejects.toBeInstanceOf(Error);
    expect(await seatStatus(db, s, ['I1'], at(31))).toEqual({ I1: 'free' });
    const h2 = await createHold(db, s, ['I1'], 'bob', 60, at(31));
    expect(h2.holdId.length).toBeGreaterThan(0);
  });
});

it('var olmayan holdId ile confirmPayment Error fırlatır', async () => {
  await withPool(async (db) => {
    const at = clock();
    await expect(confirmPayment(db, 'no-such-hold', at(0))).rejects.toBeInstanceOf(Error);
  });
});

it('aynı tutum ikinci kez onaylanınca hata vermez, satış değişmez ve koltuklar sold kalır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    const h = await createHold(db, s, ['J1', 'J2'], 'alice', 30, at(0));
    await expect(confirmPayment(db, h.holdId, at(5))).resolves.toBeUndefined();
    await expect(confirmPayment(db, h.holdId, at(60))).resolves.toBeUndefined();
    expect(await seatStatus(db, s, ['J1', 'J2'], at(120))).toEqual({ J1: 'sold', J2: 'sold' });
  });
});

it('releaseExpired süresi dolmuş tutum sayısını döndürür ve aynı zamanda ikinci çağrıda 0 döndürür', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['K1'], 'alice', 10, at(0));
    await createHold(db, s, ['K2'], 'bob', 10, at(0));
    expect(await releaseExpired(db, at(10))).toBe(2);
    expect(await releaseExpired(db, at(10))).toBe(0);
  });
});

it('releaseExpired süresi dolmamış tutumu saymaz ve onun koltuklarını held bırakır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['L1'], 'alice', 100, at(0));
    await createHold(db, s, ['L2'], 'bob', 10, at(0));
    expect(await releaseExpired(db, at(50))).toBe(1);
    expect(await seatStatus(db, s, ['L1', 'L2'], at(50))).toEqual({ L1: 'held', L2: 'free' });
  });
});

it('releaseExpired satılmış koltukları etkilemez ve saymaz', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    const h = await createHold(db, s, ['M1'], 'alice', 10, at(0));
    await confirmPayment(db, h.holdId, at(5));
    expect(await releaseExpired(db, at(100))).toBe(0);
    expect(await seatStatus(db, s, ['M1'], at(100))).toEqual({ M1: 'sold' });
  });
});

it('releaseExpired süresi dolmuş tutum yoksa 0 döndürür', async () => {
  await withPool(async (db) => {
    const at = clock();
    expect(await releaseExpired(db, at(0))).toBe(0);
  });
});

it('seatStatus istenen her koltuk için free, held veya sold değerini içeren bir kayıt döndürür', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['N1'], 'alice', 60, at(0));
    const b = await createHold(db, s, ['N2'], 'bob', 60, at(0));
    await confirmPayment(db, b.holdId, at(1));
    expect(await seatStatus(db, s, ['N1', 'N2', 'N3'], at(1))).toEqual({ N1: 'held', N2: 'sold', N3: 'free' });
  });
});

it('aynı koltuk iki eşzamanlı createHold çağrısından yalnızca birinde tutulabilir', async () => {
  await withPool(async (db1) => {
    await withPool(async (db2) => {
      const at = clock();
      const s = newShow();
      // a first sequential call makes sure the tables exist before the concurrent calls
      await seatStatus(db1, s, ['P1'], at(0));
      const results = await Promise.allSettled([
        createHold(db1, s, ['P1'], 'alice', 60, at(0)),
        createHold(db2, s, ['P1'], 'bob', 60, at(0)),
      ]);
      const fulfilled = results.filter((r) => r.status === 'fulfilled');
      const rejected = results.filter((r) => r.status === 'rejected');
      expect(fulfilled.length).toBe(1);
      expect(rejected.length).toBe(1);
      expect((rejected[0] as PromiseRejectedResult).reason).toBeInstanceOf(Error);
    });
  });
});

it('bir bağlantı havuzunda yapılan tutma, başka bir havuzdan seatStatus ile görülür', async () => {
  await withPool(async (db1) => {
    await withPool(async (db2) => {
      const at = clock();
      const s = newShow();
      await createHold(db1, s, ['Q1'], 'alice', 60, at(0));
      expect(await seatStatus(db2, s, ['Q1'], at(1))).toEqual({ Q1: 'held' });
    });
  });
});

it('aynı koltuk id’si farklı gösterimlerde birbirinden bağımsızdır', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s1 = newShow();
    const s2 = newShow();
    await createHold(db, s1, ['R1'], 'alice', 60, at(0));
    await createHold(db, s2, ['R1'], 'carol', 60, at(0));
    expect(await seatStatus(db, s2, ['R1'], at(1))).toEqual({ R1: 'held' });
  });
});

it('süresi dolmuş bir koltuk, boş bir koltukla birlikte aynı createHold isteğinde tutulabilir', async () => {
  await withPool(async (db) => {
    const at = clock();
    const s = newShow();
    await createHold(db, s, ['S1'], 'alice', 10, at(0));
    await createHold(db, s, ['S1', 'S2'], 'bob', 60, at(20));
    expect(await seatStatus(db, s, ['S1', 'S2'], at(20))).toEqual({ S1: 'held', S2: 'held' });
  });
});
