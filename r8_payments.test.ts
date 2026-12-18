import { describe, it, expect } from 'vitest';
import { Payments, IdempotencyConflictError } from './r8_payments';
import { DATABASE_URL } from './sandbox_services';

let seq = 0;
function uid(prefix: string): string {
  seq += 1;
  return prefix + '-' + String(seq);
}

async function withPayments<T>(fn: (p: Payments) => Promise<T>): Promise<T> {
  const p = new Payments(DATABASE_URL);
  await p.init();
  try {
    return await fn(p);
  } finally {
    await p.close();
  }
}

describe('ödeme kaydı', () => {
  it('yeni anahtarla ödeme replayed false ve pozitif paymentId döndürür, account ve amount geri verilir', async () => {
    await withPayments(async (p) => {
      const acc = uid('acc');
      const r = await p.pay(uid('key'), acc, 150);
      expect(r.replayed).toBe(false);
      expect(Number.isInteger(r.paymentId)).toBe(true);
      expect(r.paymentId).toBeGreaterThan(0);
      expect(r.account).toBe(acc);
      expect(r.amount).toBe(150);
    });
  });

  it('aynı anahtar aynı hesap ve tutarla tekrarlanınca replayed true ve ilk paymentId döner', async () => {
    await withPayments(async (p) => {
      const key = uid('key');
      const acc = uid('acc');
      const first = await p.pay(key, acc, 200);
      const second = await p.pay(key, acc, 200);
      expect(second.replayed).toBe(true);
      expect(second.paymentId).toBe(first.paymentId);
    });
  });

  it('tekrar eden istek başka bir Payments örneğinden gelse de ilk paymentId replayed true ile döner', async () => {
    const key = uid('key');
    const acc = uid('acc');
    const first = await withPayments((p) => p.pay(key, acc, 75));
    await withPayments(async (p2) => {
      const again = await p2.pay(key, acc, 75);
      expect(again.replayed).toBe(true);
      expect(again.paymentId).toBe(first.paymentId);
    });
  });

  it('aynı anahtar farklı hesapla gelince IdempotencyConflictError fırlatır ve kayıt eklenmez', async () => {
    await withPayments(async (p) => {
      const key = uid('key');
      const acc = uid('acc');
      const other = uid('acc');
      await p.pay(key, acc, 300);
      await expect(p.pay(key, other, 300)).rejects.toBeInstanceOf(IdempotencyConflictError);
      expect(await p.count(acc)).toBe(1);
      expect(await p.count(other)).toBe(0);
    });
  });

  it('aynı anahtar farklı tutarla gelince IdempotencyConflictError fırlatır ve kayıt eklenmez', async () => {
    await withPayments(async (p) => {
      const key = uid('key');
      const acc = uid('acc');
      await p.pay(key, acc, 400);
      await expect(p.pay(key, acc, 401)).rejects.toBeInstanceOf(IdempotencyConflictError);
      expect(await p.count(acc)).toBe(1);
    });
  });

  it('aynı anahtarla eşzamanlı 8 istek tek kayıt oluşturur, hepsi aynı paymentId alır, yalnız biri replayed false', async () => {
    await withPayments(async (p) => {
      const key = uid('key');
      const acc = uid('acc');
      const calls: Promise<{ paymentId: number; account: string; amount: number; replayed: boolean }>[] = [];
      for (let i = 0; i < 8; i += 1) {
        calls.push(p.pay(key, acc, 500));
      }
      const results = await Promise.all(calls);
      const ids = new Set(results.map((r) => r.paymentId));
      expect(ids.size).toBe(1);
      const fresh = results.filter((r) => r.replayed === false);
      expect(fresh.length).toBe(1);
      expect(await p.count(acc)).toBe(1);
    });
  });

  it('ödeme PostgreSQL\'de saklanır: yeni bir Payments örneği aynı veritabanında kaydı sayar', async () => {
    const acc = uid('acc');
    await withPayments((p) => p.pay(uid('key'), acc, 42));
    await withPayments(async (p2) => {
      expect(await p2.count(acc)).toBe(1);
    });
  });

  it('init tablo yoksa oluşturur ve iki kez çağrılması hata vermez', async () => {
    const p = new Payments(DATABASE_URL);
    try {
      await p.init();
      await p.init();
      const acc = uid('acc');
      const r = await p.pay(uid('key'), acc, 10);
      expect(r.replayed).toBe(false);
      expect(r.paymentId).toBeGreaterThan(0);
    } finally {
      await p.close();
    }
  });

  it('count hesabın ödeme kayıt sayısını döner, tekrarlar kayıt eklemez', async () => {
    await withPayments(async (p) => {
      const acc = uid('acc');
      await p.pay(uid('key'), acc, 1);
      await p.pay(uid('key'), acc, 2);
      expect(await p.count(acc)).toBe(2);
      const key = uid('key');
      await p.pay(key, acc, 3);
      await p.pay(key, acc, 3);
      await p.pay(key, acc, 3);
      expect(await p.count(acc)).toBe(3);
    });
  });

  it('count hiç ödemesi olmayan hesap için 0 döner', async () => {
    await withPayments(async (p) => {
      expect(await p.count(uid('empty'))).toBe(0);
    });
  });

  it('close bağlantıları kapatır ve Promise void olarak çözülür', async () => {
    const p = new Payments(DATABASE_URL);
    await p.init();
    await expect(p.close()).resolves.toBeUndefined();
  });

  it('IdempotencyConflictError bir Error örneğidir', () => {
    const e = new IdempotencyConflictError();
    expect(e).toBeInstanceOf(Error);
  });
});
