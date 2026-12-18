import { describe, it, expect } from 'vitest';
import { DATABASE_URL } from './sandbox_services';
import { Wallets, type TransferResult } from './r8_wallet';

let seq = 0;
const newId = (prefix: string): string => `${prefix}_${++seq}`;

async function fresh(): Promise<Wallets> {
  const w = new Wallets(DATABASE_URL);
  await w.init();
  return w;
}

describe('Wallets', () => {
  it('init tablo yoksa oluşturur ve iki kez çağrılması hata vermez', async () => {
    const w = new Wallets(DATABASE_URL);
    try {
      await w.init();
      await w.init();
      const id = newId('init');
      await w.open(id, 10);
      expect(await w.balance(id)).toBe(10);
    } finally {
      await w.close();
    }
  });

  it('open ile açılan cüzdanın bakiyesi balance ile sayı olarak okunur', async () => {
    const w = await fresh();
    try {
      const id = newId('open');
      await w.open(id, 1234);
      const b = await w.balance(id);
      expect(typeof b).toBe('number');
      expect(b).toBe(1234);
    } finally {
      await w.close();
    }
  });

  it('bilinmeyen cüzdanın balance değeri undefined döner', async () => {
    const w = await fresh();
    try {
      expect(await w.balance(newId('nobody'))).toBeUndefined();
    } finally {
      await w.close();
    }
  });

  it('başarılı transfer gönderenden düşer, alıcıya ekler ve ok döner', async () => {
    const w = await fresh();
    try {
      const a = newId('ok_a');
      const b = newId('ok_b');
      await w.open(a, 500);
      await w.open(b, 100);
      const r = await w.transfer(a, b, 120);
      expect(r).toBe('ok');
      expect(await w.balance(a)).toBe(380);
      expect(await w.balance(b)).toBe(220);
    } finally {
      await w.close();
    }
  });

  it('tutarın tamamı kadar transfer yapılabilir ve gönderenin bakiyesi 0 olur', async () => {
    const w = await fresh();
    try {
      const a = newId('all_a');
      const b = newId('all_b');
      await w.open(a, 75);
      await w.open(b, 0);
      expect(await w.transfer(a, b, 75)).toBe('ok');
      expect(await w.balance(a)).toBe(0);
      expect(await w.balance(b)).toBe(75);
    } finally {
      await w.close();
    }
  });

  it('bakiyeden bir fazla transfer insufficient döner ve hiçbir bakiye değişmez', async () => {
    const w = await fresh();
    try {
      const a = newId('ins_a');
      const b = newId('ins_b');
      await w.open(a, 50);
      await w.open(b, 7);
      expect(await w.transfer(a, b, 51)).toBe('insufficient');
      expect(await w.balance(a)).toBe(50);
      expect(await w.balance(b)).toBe(7);
    } finally {
      await w.close();
    }
  });

  it('tutar 0 ise invalid_amount döner ve bakiyeler değişmez', async () => {
    const w = await fresh();
    try {
      const a = newId('zero_a');
      const b = newId('zero_b');
      await w.open(a, 50);
      await w.open(b, 5);
      expect(await w.transfer(a, b, 0)).toBe('invalid_amount');
      expect(await w.balance(a)).toBe(50);
      expect(await w.balance(b)).toBe(5);
    } finally {
      await w.close();
    }
  });

  it('negatif tutar invalid_amount döner ve bakiyeler değişmez', async () => {
    const w = await fresh();
    try {
      const a = newId('neg_a');
      const b = newId('neg_b');
      await w.open(a, 50);
      await w.open(b, 5);
      expect(await w.transfer(a, b, -1)).toBe('invalid_amount');
      expect(await w.balance(a)).toBe(50);
      expect(await w.balance(b)).toBe(5);
    } finally {
      await w.close();
    }
  });

  it('kuruş cinsinden tam sayı olmayan tutar (1.5) invalid_amount döner', async () => {
    const w = await fresh();
    try {
      const a = newId('frac_a');
      const b = newId('frac_b');
      await w.open(a, 50);
      await w.open(b, 5);
      expect(await w.transfer(a, b, 1.5)).toBe('invalid_amount');
      expect(await w.balance(a)).toBe(50);
      expect(await w.balance(b)).toBe(5);
    } finally {
      await w.close();
    }
  });

  it('1 kuruşluk transfer kabul edilir ve ok döner', async () => {
    const w = await fresh();
    try {
      const a = newId('one_a');
      const b = newId('one_b');
      await w.open(a, 1);
      await w.open(b, 0);
      expect(await w.transfer(a, b, 1)).toBe('ok');
      expect(await w.balance(a)).toBe(0);
      expect(await w.balance(b)).toBe(1);
    } finally {
      await w.close();
    }
  });

  it('gönderen ile alıcı aynıysa invalid_amount döner ve bakiye değişmez', async () => {
    const w = await fresh();
    try {
      const a = newId('same_a');
      await w.open(a, 90);
      expect(await w.transfer(a, a, 10)).toBe('invalid_amount');
      expect(await w.balance(a)).toBe(90);
    } finally {
      await w.close();
    }
  });

  it('gönderen ile alıcı aynı ve cüzdan yoksa invalid_amount döner', async () => {
    const w = await fresh();
    try {
      const ghost = newId('ghost');
      const r: TransferResult = await w.transfer(ghost, ghost, 10);
      expect(r).toBe('invalid_amount');
    } finally {
      await w.close();
    }
  });

  it('gönderen yoksa unknown_account döner ve alıcının bakiyesi değişmez', async () => {
    const w = await fresh();
    try {
      const b = newId('unk_b');
      await w.open(b, 40);
      expect(await w.transfer(newId('nosender'), b, 10)).toBe('unknown_account');
      expect(await w.balance(b)).toBe(40);
    } finally {
      await w.close();
    }
  });

  it('alıcı yoksa unknown_account döner ve gönderenin bakiyesi değişmez', async () => {
    const w = await fresh();
    try {
      const a = newId('unk_a');
      await w.open(a, 40);
      expect(await w.transfer(a, newId('norecv'), 10)).toBe('unknown_account');
      expect(await w.balance(a)).toBe(40);
    } finally {
      await w.close();
    }
  });

  it('bakiyeler aynı veritabanını kullanan farklı Wallets örneklerinde görünür', async () => {
    const w1 = await fresh();
    const w2 = new Wallets(DATABASE_URL);
    try {
      const a = newId('share_a');
      const b = newId('share_b');
      await w1.open(a, 300);
      await w1.open(b, 0);
      expect(await w2.balance(a)).toBe(300);
      expect(await w2.transfer(a, b, 100)).toBe('ok');
      expect(await w1.balance(a)).toBe(200);
      expect(await w1.balance(b)).toBe(100);
    } finally {
      await w2.close();
      await w1.close();
    }
  });

  it('close çağrısı promise olarak çözülür', async () => {
    const w = await fresh();
    await expect(w.close()).resolves.toBeUndefined();
  });

  it('çift yönlü eşzamanlı transferlerde hiçbir çağrı hata fırlatmaz, her biri TransferResult döner', async () => {
    const w = await fresh();
    try {
      const a = newId('conc_a');
      const b = newId('conc_b');
      await w.open(a, 1000);
      await w.open(b, 1000);
      const calls: Promise<TransferResult>[] = [];
      for (let i = 0; i < 40; i++) {
        calls.push(w.transfer(a, b, 10));
        calls.push(w.transfer(b, a, 5));
      }
      const results = await Promise.all(calls);
      const allowed = ['ok', 'insufficient', 'unknown_account', 'invalid_amount'];
      expect(results.length).toBe(80);
      for (const r of results) {
        expect(allowed).toContain(r);
      }
    } finally {
      await w.close();
    }
  });

  it('eşzamanlı transferlerde toplam bakiye korunur ve hiçbir bakiye eksiye düşmez', async () => {
    const w = await fresh();
    try {
      const a = newId('sum_a');
      const b = newId('sum_b');
      await w.open(a, 1000);
      await w.open(b, 1000);
      const calls: Promise<TransferResult>[] = [];
      for (let i = 0; i < 40; i++) {
        calls.push(w.transfer(a, b, 10));
        calls.push(w.transfer(b, a, 5));
      }
      await Promise.all(calls);
      const ba = await w.balance(a);
      const bb = await w.balance(b);
      expect(ba! + bb!).toBe(2000);
      expect(ba!).toBeGreaterThanOrEqual(0);
      expect(bb!).toBeGreaterThanOrEqual(0);
    } finally {
      await w.close();
    }
  });

  it('farklı örneklerden eşzamanlı transferlerde toplam bakiye korunur ve hata fırlatılmaz', async () => {
    const w1 = await fresh();
    const w2 = new Wallets(DATABASE_URL);
    try {
      const a = newId('multi_a');
      const b = newId('multi_b');
      await w1.open(a, 500);
      await w1.open(b, 500);
      const calls: Promise<TransferResult>[] = [];
      for (let i = 0; i < 25; i++) {
        calls.push(w1.transfer(a, b, 7));
        calls.push(w2.transfer(b, a, 3));
      }
      const results = await Promise.all(calls);
      expect(results.length).toBe(50);
      const ba = await w1.balance(a);
      const bb = await w2.balance(b);
      expect(ba! + bb!).toBe(1000);
      expect(ba!).toBeGreaterThanOrEqual(0);
      expect(bb!).toBeGreaterThanOrEqual(0);
    } finally {
      await w2.close();
      await w1.close();
    }
  });

  it('bakiyeden fazla eşzamanlı transferde yalnızca bakiye kadar ok döner ve gönderen 0 olur', async () => {
    const w = await fresh();
    try {
      const s = newId('over_s');
      const r = newId('over_r');
      await w.open(s, 100);
      await w.open(r, 0);
      const calls: Promise<TransferResult>[] = [];
      for (let i = 0; i < 25; i++) {
        calls.push(w.transfer(s, r, 10));
      }
      const results = await Promise.all(calls);
      expect(results.filter((x) => x === 'ok').length).toBe(10);
      expect(results.filter((x) => x === 'insufficient').length).toBe(15);
      expect(await w.balance(s)).toBe(0);
      expect(await w.balance(r)).toBe(100);
    } finally {
      await w.close();
    }
  });
});
