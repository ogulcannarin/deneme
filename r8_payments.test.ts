import { describe, it, expect } from 'vitest';
import { Payments, IdempotencyConflictError } from './r8_payments';
import { DATABASE_URL } from './sandbox_services';

async function open(): Promise<Payments> {
  const p = new Payments(DATABASE_URL);
  await p.init();
  return p;
}

describe('r1: modül ve dışa açık arayüz', () => {
  it('r8_payments.ts Payments sınıfını dışa aktarır', async () => {
    const p = new Payments(DATABASE_URL);
    expect(p).toBeInstanceOf(Payments);
    await p.close();
  });

  it('IdempotencyConflictError sınıfı Error sınıfının bir alt sınıfıdır', async () => {
    const p = await open();
    try {
      await p.pay('r8-sub-1', 'r8-acc-sub', 1);
      const err = await p.pay('r8-sub-1', 'r8-acc-sub-2', 1).catch((x: unknown) => x);
      expect(err).toBeInstanceOf(IdempotencyConflictError);
      expect(err).toBeInstanceOf(Error);
    } finally {
      await p.close();
    }
  });
});

describe('r3: init tablo oluşturma', () => {
  it('init sonrası hesap için count 0 döner, yani ödeme tablosu hazırdır', async () => {
    const p = new Payments(DATABASE_URL);
    try {
      await p.init();
      expect(await p.count('r8-init-acc')).toBe(0);
    } finally {
      await p.close();
    }
  });
});

describe('r4: yeni anahtarla ödeme', () => {
  it('yeni anahtarla gelen ödeme replayed false, pozitif paymentId, hesap ve tutar ile kaydedilir', async () => {
    const p = await open();
    try {
      const r = await p.pay('r8-new-1', 'r8-acc-new-1', 150);
      expect(r.replayed).toBe(false);
      expect(r.paymentId).toBeGreaterThan(0);
      expect(r.account).toBe('r8-acc-new-1');
      expect(r.amount).toBe(150);
      expect(await p.count('r8-acc-new-1')).toBe(1);
    } finally {
      await p.close();
    }
  });
});

describe('r5: aynı anahtar aynı hesap ve tutar ile tekrar', () => {
  it('aynı anahtar aynı hesap ve tutarla tekrar gelince ilk paymentId replayed true ile döner ve yeni kayıt açılmaz', async () => {
    const p = await open();
    try {
      const first = await p.pay('r8-replay-1', 'r8-acc-replay-1', 200);
      const second = await p.pay('r8-replay-1', 'r8-acc-replay-1', 200);
      expect(second.replayed).toBe(true);
      expect(second.paymentId).toBe(first.paymentId);
      expect(await p.count('r8-acc-replay-1')).toBe(1);
    } finally {
      await p.close();
    }
  });

  it('tekrar gelen istek başka bir Payments örneğinden gelse bile ilk paymentId replayed true ile döner', async () => {
    const a = await open();
    const b = await open();
    try {
      const first = await a.pay('r8-replay-2', 'r8-acc-replay-2', 300);
      const second = await b.pay('r8-replay-2', 'r8-acc-replay-2', 300);
      expect(second.replayed).toBe(true);
      expect(second.paymentId).toBe(first.paymentId);
    } finally {
      await a.close();
      await b.close();
    }
  });
});

describe('r6: aynı anahtar farklı hesap veya tutarla', () => {
  it('aynı anahtar farklı hesapla gelirse IdempotencyConflictError fırlatılır ve hiçbir kayıt yapılmaz', async () => {
    const p = await open();
    try {
      await p.pay('r8-conf-1', 'r8-acc-conf-a', 100);
      await expect(p.pay('r8-conf-1', 'r8-acc-conf-b', 100)).rejects.toBeInstanceOf(IdempotencyConflictError);
      expect(await p.count('r8-acc-conf-b')).toBe(0);
      expect(await p.count('r8-acc-conf-a')).toBe(1);
    } finally {
      await p.close();
    }
  });

  it('aynı anahtar farklı tutarla gelirse IdempotencyConflictError fırlatılır ve hiçbir kayıt yapılmaz', async () => {
    const p = await open();
    try {
      await p.pay('r8-conf-2', 'r8-acc-conf-amt', 100);
      await expect(p.pay('r8-conf-2', 'r8-acc-conf-amt', 101)).rejects.toBeInstanceOf(IdempotencyConflictError);
      expect(await p.count('r8-acc-conf-amt')).toBe(1);
    } finally {
      await p.close();
    }
  });

  it('farklı hesap çakışması başka bir Payments örneğinden gelse de IdempotencyConflictError ile reddedilir ve hiçbir kayıt yapılmaz', async () => {
    const a = await open();
    const b = await open();
    try {
      await a.pay('r8-conf-3', 'r8-acc-conf-x', 50);
      const err = await b.pay('r8-conf-3', 'r8-acc-conf-y', 50).catch((x: unknown) => x);
      expect(err).toBeInstanceOf(IdempotencyConflictError);
      expect(await a.count('r8-acc-conf-y')).toBe(0);
      expect(await a.count('r8-acc-conf-x')).toBe(1);
    } finally {
      await a.close();
      await b.close();
    }
  });
});

describe('r7: eşzamanlı istekler', () => {
  it('aynı anahtarla eşzamanlı gelen 10 istekte tek ödeme kaydı oluşur, hepsi aynı paymentId alır ve yalnız biri replayed false olur', async () => {
    const p = await open();
    try {
      const calls = [];
      for (let i = 0; i < 10; i++) {
        calls.push(p.pay('r8-conc-1', 'r8-acc-conc-1', 75));
      }
      const results = await Promise.all(calls);
      const ids = new Set(results.map((r) => r.paymentId));
      expect(ids.size).toBe(1);
      expect(results[0].paymentId).toBeGreaterThan(0);
      expect(results.filter((r) => r.replayed === false).length).toBe(1);
      expect(results.filter((r) => r.replayed === true).length).toBe(9);
      expect(await p.count('r8-acc-conc-1')).toBe(1);
    } finally {
      await p.close();
    }
  });
});

describe('r8: count', () => {
  it('count hesabın ödeme kayıt sayısını döner ve tekrar eden (replayed) çağrılar sayıya eklenmez', async () => {
    const p = await open();
    try {
      await p.pay('r8-cnt-1', 'r8-acc-cnt', 10);
      await p.pay('r8-cnt-2', 'r8-acc-cnt', 20);
      await p.pay('r8-cnt-1', 'r8-acc-cnt', 10);
      await p.pay('r8-cnt-2', 'r8-acc-cnt', 20);
      expect(await p.count('r8-acc-cnt')).toBe(2);
    } finally {
      await p.close();
    }
  });

  it('count yalnız istenen hesabın kayıtlarını sayar', async () => {
    const p = await open();
    try {
      await p.pay('r8-iso-1', 'r8-acc-iso-a', 10);
      await p.pay('r8-iso-2', 'r8-acc-iso-b', 10);
      expect(await p.count('r8-acc-iso-a')).toBe(1);
      expect(await p.count('r8-acc-iso-b')).toBe(1);
    } finally {
      await p.close();
    }
  });

  it('hiç ödemesi olmayan hesap için count 0 döner', async () => {
    const p = await open();
    try {
      expect(await p.count('r8-acc-none-at-all')).toBe(0);
    } finally {
      await p.close();
    }
  });
});

describe('r9: close', () => {
  it('close sonrası veritabanı bağlantısı kapanır ve aynı örnekle yapılan sorgu hata verir', async () => {
    const p = await open();
    await p.close();
    const err = await p.count('r8-acc-closed').catch((x: unknown) => x);
    expect(err).toBeInstanceOf(Error);
  });
});
