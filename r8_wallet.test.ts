import { describe, it, expect } from 'vitest';
import { Wallets, type TransferResult } from './r8_wallet';
import { DATABASE_URL } from './sandbox_services';

async function withWallets<T>(fn: (w: Wallets) => Promise<T>): Promise<T> {
  const w = new Wallets(DATABASE_URL);
  await w.init();
  try {
    return await fn(w);
  } finally {
    await w.close();
  }
}

async function storm(prefix: string): Promise<{ results: TransferResult[]; balances: (number | undefined)[] }> {
  const ids = [0, 1, 2, 3].map((i) => prefix + i);
  const setup = new Wallets(DATABASE_URL);
  const ws = [0, 1, 2].map(() => new Wallets(DATABASE_URL));
  try {
    await setup.init();
    for (const id of ids) {
      await setup.open(id, 50);
    }
    await Promise.all(ws.map((w) => w.init()));
    const jobs: Promise<TransferResult>[] = [];
    for (let i = 0; i < 120; i++) {
      const from = ids[i % 4];
      const to = ids[(i * 3 + 1) % 4];
      jobs.push(ws[i % 3].transfer(from, to, (i % 5) + 1));
    }
    const results = await Promise.all(jobs);
    const balances = await Promise.all(ids.map((id) => setup.balance(id)));
    return { results, balances };
  } finally {
    await Promise.all(ws.map((w) => w.close()));
    await setup.close();
  }
}

describe('r8 cüzdan transferleri', () => {
  it('init() wallets tablosunu oluşturur; sonrasında open ile açılan cüzdanın bakiyesi balance ile okunur', async () => {
    await withWallets(async (w) => {
      await w.open('t1_a', 10);
      expect(await w.balance('t1_a')).toBe(10);
    });
  });

  it('open() cüzdanı verilen başlangıç bakiyesiyle oluşturur ve balance() onu döndürür', async () => {
    await withWallets(async (w) => {
      await w.open('t2_a', 250);
      expect(await w.balance('t2_a')).toBe(250);
    });
  });

  it('balance() bilinmeyen cüzdan için undefined döndürür', async () => {
    await withWallets(async (w) => {
      expect(await w.balance('t3_nobody')).toBeUndefined();
    });
  });

  it('başarılı transfer: tutar göndericiden düşer, alıcıya eklenir ve ok döner', async () => {
    await withWallets(async (w) => {
      await w.open('t5_from', 100);
      await w.open('t5_to', 20);
      expect(await w.transfer('t5_from', 't5_to', 30)).toBe('ok');
      expect(await w.balance('t5_from')).toBe(70);
      expect(await w.balance('t5_to')).toBe(50);
    });
  });

  it('gönderenin bakiyesi tam tutara eşitse transfer ok döner ve gönderen sıfıra düşer', async () => {
    await withWallets(async (w) => {
      await w.open('t6_from', 40);
      await w.open('t6_to', 0);
      expect(await w.transfer('t6_from', 't6_to', 40)).toBe('ok');
      expect(await w.balance('t6_from')).toBe(0);
      expect(await w.balance('t6_to')).toBe(40);
    });
  });

  it('gönderenin bakiyesi yetmezse insufficient döner ve hiçbir bakiye değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t7_from', 30);
      await w.open('t7_to', 5);
      expect(await w.transfer('t7_from', 't7_to', 60)).toBe('insufficient');
      expect(await w.balance('t7_from')).toBe(30);
      expect(await w.balance('t7_to')).toBe(5);
    });
  });

  it('tutar gönderen bakiyesinden tam bir fazlaysa insufficient döner ve bakiyeler değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t8_from', 30);
      await w.open('t8_to', 5);
      expect(await w.transfer('t8_from', 't8_to', 31)).toBe('insufficient');
      expect(await w.balance('t8_from')).toBe(30);
      expect(await w.balance('t8_to')).toBe(5);
    });
  });

  it('gönderen bilinmiyorsa unknown_account döner ve alıcının bakiyesi değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t9_to', 15);
      expect(await w.transfer('t9_nobody', 't9_to', 5)).toBe('unknown_account');
      expect(await w.balance('t9_to')).toBe(15);
    });
  });

  it('alıcı bilinmiyorsa unknown_account döner ve göndericinin bakiyesi değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t10_from', 15);
      expect(await w.transfer('t10_from', 't10_nobody', 5)).toBe('unknown_account');
      expect(await w.balance('t10_from')).toBe(15);
    });
  });

  it('tutar 0 ise invalid_amount döner ve bakiyeler değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t11_from', 10);
      await w.open('t11_to', 10);
      expect(await w.transfer('t11_from', 't11_to', 0)).toBe('invalid_amount');
      expect(await w.balance('t11_from')).toBe(10);
      expect(await w.balance('t11_to')).toBe(10);
    });
  });

  it('tutar negatifse (-5) invalid_amount döner ve bakiyeler değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t12_from', 10);
      await w.open('t12_to', 10);
      expect(await w.transfer('t12_from', 't12_to', -5)).toBe('invalid_amount');
      expect(await w.balance('t12_from')).toBe(10);
      expect(await w.balance('t12_to')).toBe(10);
    });
  });

  it('tutar tam sayı değilse (1.5) invalid_amount döner ve bakiyeler değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t13_from', 10);
      await w.open('t13_to', 10);
      expect(await w.transfer('t13_from', 't13_to', 1.5)).toBe('invalid_amount');
      expect(await w.balance('t13_from')).toBe(10);
      expect(await w.balance('t13_to')).toBe(10);
    });
  });

  it('tutar 1 kuruş ise transfer kabul edilir ve ok döner', async () => {
    await withWallets(async (w) => {
      await w.open('t14_from', 1);
      await w.open('t14_to', 0);
      expect(await w.transfer('t14_from', 't14_to', 1)).toBe('ok');
      expect(await w.balance('t14_from')).toBe(0);
      expect(await w.balance('t14_to')).toBe(1);
    });
  });

  it('from ve to aynı varolan cüzdansa invalid_amount döner ve bakiye değişmez', async () => {
    await withWallets(async (w) => {
      await w.open('t15_a', 50);
      expect(await w.transfer('t15_a', 't15_a', 10)).toBe('invalid_amount');
      expect(await w.balance('t15_a')).toBe(50);
    });
  });

  it('from ve to aynı bilinmeyen cüzdansa ve tutar geçerliyse invalid_amount döner', async () => {
    await withWallets(async (w) => {
      expect(await w.transfer('t16_nobody', 't16_nobody', 10)).toBe('invalid_amount');
      expect(await w.balance('t16_nobody')).toBeUndefined();
    });
  });

  it('ardışık transferlerin sonuçları birikir', async () => {
    await withWallets(async (w) => {
      await w.open('t17_a', 100);
      await w.open('t17_b', 0);
      expect(await w.transfer('t17_a', 't17_b', 10)).toBe('ok');
      expect(await w.transfer('t17_b', 't17_a', 4)).toBe('ok');
      expect(await w.transfer('t17_a', 't17_b', 6)).toBe('ok');
      expect(await w.balance('t17_a')).toBe(88);
      expect(await w.balance('t17_b')).toBe(12);
    });
  });

  it('çok sayıda eşzamanlı transfer hiçbir çağrıda hata fırlatmaz; her biri bir TransferResult döner', async () => {
    const { results } = await storm('t18_');
    expect(results.length).toBe(120);
    for (const r of results) {
      expect(['ok', 'insufficient', 'unknown_account', 'invalid_amount']).toContain(r);
    }
  });

  it('eşzamanlı transferlerde toplam para korunur', async () => {
    const { balances } = await storm('t19_');
    expect(balances.length).toBe(4);
    const total = balances.reduce<number>((sum, b) => sum + (b ?? 0), 0);
    expect(total).toBe(200);
  });

  it('eşzamanlı transferlerde hiçbir bakiye eksiye düşmez', async () => {
    const { balances } = await storm('t20_');
    for (const b of balances) {
      expect(b).toBeDefined();
      expect(b ?? 0).toBeGreaterThanOrEqual(0);
    }
  });
});
