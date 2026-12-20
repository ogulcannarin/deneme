import { describe, it, expect } from 'vitest';
import { InvoiceBook, UnknownDraft } from './invoice_numbers';
import { DATABASE_URL } from './sandbox_services';

let counter = 0;
function freshSeries(len: number): string {
  counter += 1;
  let n = counter;
  let s = '';
  for (let i = 0; i < len; i++) {
    s = String.fromCharCode(65 + (n % 26)) + s;
    n = Math.floor(n / 26);
  }
  return s;
}

function seq(n: number): string {
  return String(n).padStart(6, '0');
}

async function withBook(fn: (b: InvoiceBook) => Promise<void>): Promise<void> {
  const b = new InvoiceBook(DATABASE_URL);
  await b.init();
  try {
    await fn(b);
  } finally {
    await b.close();
  }
}

describe('fatura numaralari', () => {
  it('İki InvoiceBook nesnesi aynı DATABASE_URL ile çalışır: biri kestiği faturayı diğeri bulur', async () => {
    const b1 = new InvoiceBook(DATABASE_URL);
    const b2 = new InvoiceBook(DATABASE_URL);
    try {
      await b1.init();
      await b2.init();
      const s = freshSeries(2);
      const id = await b1.draft(s, 'Ali', 1000);
      const n = await b1.issue(id, '2026-03-01');
      const inv = await b2.find(n);
      expect(inv?.number).toBe(n);
    } finally {
      await b1.close();
      await b2.close();
    }
  });

  it('Bir InvoiceBook tarafından açılan taslak, başka bir InvoiceBook ile kesilebilir', async () => {
    const b1 = new InvoiceBook(DATABASE_URL);
    const b2 = new InvoiceBook(DATABASE_URL);
    try {
      await b1.init();
      await b2.init();
      const s = freshSeries(3);
      const id = await b1.draft(s, 'Veli', 500);
      const n = await b2.issue(id, '2026-03-01');
      expect(n).toBe(`${s}-2026-000001`);
    } finally {
      await b1.close();
      await b2.close();
    }
  });

  it('init tekrar çağrılabilir ve aynı veritabanına yeni bir InvoiceBook için de hata vermez', async () => {
    const b1 = new InvoiceBook(DATABASE_URL);
    const b2 = new InvoiceBook(DATABASE_URL);
    try {
      await b1.init();
      await expect(b1.init()).resolves.toBeUndefined();
      await expect(b2.init()).resolves.toBeUndefined();
    } finally {
      await b1.close();
      await b2.close();
    }
  });

  it('draft sayısal bir kimlik (number) döner', async () => {
    await withBook(async (b) => {
      const id = await b.draft(freshSeries(2), 'Ali', 100);
      expect(typeof id).toBe('number');
      expect(Number.isInteger(id)).toBe(true);
    });
  });

  it('Taslak açmak numara harcamaz: önce açılan taslak sonra kesilirse seri ve yıl için ilk numara 000001 olur', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const first = await b.draft(s, 'A', 100);
      const second = await b.draft(s, 'B', 200);
      expect(await b.issue(second, '2026-01-10')).toBe(`${s}-2026-${seq(1)}`);
      expect(await b.issue(first, '2026-01-11')).toBe(`${s}-2026-${seq(2)}`);
    });
  });

  it('draft 2 ve 5 harfli büyük harf seriyi kabul eder', async () => {
    await withBook(async (b) => {
      const s2 = freshSeries(2);
      const s5 = freshSeries(5);
      const id2 = await b.draft(s2, 'A', 100);
      const id5 = await b.draft(s5, 'A', 100);
      expect(await b.issue(id2, '2026-01-01')).toBe(`${s2}-2026-000001`);
      expect(await b.issue(id5, '2026-01-01')).toBe(`${s5}-2026-000001`);
    });
  });

  it('draft 1 harfli seriyi RangeError ile reddeder', async () => {
    await withBook(async (b) => {
      await expect(b.draft('A', 'X', 100)).rejects.toThrow(RangeError);
    });
  });

  it('draft 6 harfli seriyi RangeError ile reddeder', async () => {
    await withBook(async (b) => {
      await expect(b.draft('ABCDEF', 'X', 100)).rejects.toThrow(RangeError);
    });
  });

  it('draft küçük harf içeren ya da rakamlı seriyi RangeError ile reddeder', async () => {
    await withBook(async (b) => {
      for (const bad of ['ab', 'Ab', 'A1', 'AB1', 'A-B']) {
        await expect(b.draft(bad, 'X', 100)).rejects.toThrow(RangeError);
      }
    });
  });

  it('draft tutar olarak 1 kuruşu kabul eder', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const id = await b.draft(s, 'X', 1);
      await b.issue(id, '2026-01-01');
      const t = await b.totals(s, 2026);
      expect(t.amount).toBe(1);
      expect(t.count).toBe(1);
    });
  });

  it('draft tutar 0 için RangeError fırlatır', async () => {
    await withBook(async (b) => {
      await expect(b.draft(freshSeries(2), 'X', 0)).rejects.toThrow(RangeError);
    });
  });

  it('draft negatif tutar için RangeError fırlatır', async () => {
    await withBook(async (b) => {
      await expect(b.draft(freshSeries(2), 'X', -5)).rejects.toThrow(RangeError);
    });
  });

  it('draft tam sayı olmayan tutar (10.5) için RangeError fırlatır', async () => {
    await withBook(async (b) => {
      await expect(b.draft(freshSeries(2), 'X', 10.5)).rejects.toThrow(RangeError);
    });
  });

  it('issue numarayı SERI-YIL-SIRA biçiminde, sıra altı haneli döner (örn. AB-2026-000001)', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const id = await b.draft(s, 'X', 100);
      expect(await b.issue(id, '2026-05-01')).toBe(`${s}-2026-000001`);
    });
  });

  it('Fatura yılı, issue a verilen tarihin yılıdır: 2027-01-02 tarihi SERI-2027-000001 üretir', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const id = await b.draft(s, 'X', 100);
      expect(await b.issue(id, '2027-01-02')).toBe(`${s}-2027-000001`);
    });
  });

  it('Sıra her seri ve yıl için 1den başlar ve 1, 2, 3 diye boşluksuz ilerler', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const results: string[] = [];
      for (let i = 0; i < 3; i++) {
        const id = await b.draft(s, 'X', 100);
        results.push(await b.issue(id, '2026-02-0' + (i + 1)));
      }
      expect(results).toEqual([`${s}-2026-000001`, `${s}-2026-000002`, `${s}-2026-000003`]);
    });
  });

  it('Farklı seriler birbirinden bağımsızdır: ikisi de 000001 ile başlar', async () => {
    await withBook(async (b) => {
      const s1 = freshSeries(2);
      const s2 = freshSeries(2);
      const id1 = await b.draft(s1, 'X', 100);
      const id2 = await b.draft(s2, 'X', 100);
      expect(await b.issue(id1, '2026-01-01')).toBe(`${s1}-2026-000001`);
      expect(await b.issue(id2, '2026-01-01')).toBe(`${s2}-2026-000001`);
    });
  });

  it('Aynı seri farklı yıllarda bağımsızdır: yeni yıl 000001 ile başlar', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const id1 = await b.draft(s, 'X', 100);
      const id2 = await b.draft(s, 'X', 100);
      expect(await b.issue(id1, '2026-12-31')).toBe(`${s}-2026-000001`);
      expect(await b.issue(id2, '2027-01-01')).toBe(`${s}-2027-000001`);
    });
  });

  it('Geçersiz tarihle yapılan issue RangeError fırlatır, taslak açık kalır ve numara harcanmaz', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const id = await b.draft(s, 'X', 100);
      await expect(b.issue(id, '2026-02-30')).rejects.toThrow(RangeError);
      expect(await b.issue(id, '2026-02-03')).toBe(`${s}-2026-000001`);
    });
  });

  it('Son faturadan önceki tarihle yapılan issue RangeError fırlatır ve numara harcamaz', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const a = await b.draft(s, 'X', 100);
      const bb = await b.draft(s, 'X', 100);
      const c = await b.draft(s, 'X', 100);
      expect(await b.issue(a, '2026-03-10')).toBe(`${s}-2026-000001`);
      await expect(b.issue(bb, '2026-03-09')).rejects.toThrow(RangeError);
      expect(await b.issue(c, '2026-03-10')).toBe(`${s}-2026-000002`);
    });
  });

  it('Gerçek olmayan tarihler (2026-02-30, 2026-13-01, 2026-00-10, 2025-02-29) RangeError fırlatır', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      for (const bad of ['2026-02-30', '2026-13-01', '2026-00-10', '2025-02-29']) {
        const id = await b.draft(s, 'X', 100);
        await expect(b.issue(id, bad)).rejects.toThrow(RangeError);
      }
      const id = await b.draft(s, 'X', 100);
      expect(await b.issue(id, '2026-02-03')).toBe(`${s}-2026-000001`);
    });
  });

  it('YYYY-MM-DD biçimi dışındaki tarihler (26-05-01, 2026-5-1, 2026/05/01) RangeError fırlatır', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      for (const bad of ['26-05-01', '2026-5-1', '2026/05/01']) {
        const id = await b.draft(s, 'X', 100);
        await expect(b.issue(id, bad)).rejects.toThrow(RangeError);
      }
    });
  });

  it('Artık yıl günü 2028-02-29 geçerli tarih olarak kabul edilir', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const id = await b.draft(s, 'X', 100);
      expect(await b.issue(id, '2028-02-29')).toBe(`${s}-2028-000001`);
    });
  });

  it('Tarih, aynı seri ve yılın son faturasının tarihinden önceyse RangeError fırlatır', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const a = await b.draft(s, 'X', 100);
      const bb = await b.draft(s, 'X', 100);
      await b.issue(a, '2026-04-10');
      await expect(b.issue(bb, '2026-04-09')).rejects.toThrow(RangeError);
    });
  });

  it('Tarih, son faturanın tarihine eşitse kabul edilir ve sıra devam eder', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const a = await b.draft(s, 'X', 100);
      const bb = await b.draft(s, 'X', 100);
      await b.issue(a, '2026-04-10');
      expect(await b.issue(bb, '2026-04-10')).toBe(`${s}-2026-000002`);
    });
  });

  it('İptal edilmiş fatura da son fatura sayılır: alt sınırı onun tarihidir', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const a = await b.draft(s, 'X', 100);
      const bb = await b.draft(s, 'X', 100);
      const c = await b.draft(s, 'X', 100);
      const n = await b.issue(a, '2026-03-10');
      expect(await b.cancel(n, 'hata')).toBe(true);
      await expect(b.issue(bb, '2026-03-09')).rejects.toThrow(RangeError);
      expect(await b.issue(c, '2026-03-10')).toBe(`${s}-2026-000002`);
    });
  });

  it('Alt sınır seriye ve yıla göredir: başka seri ya da yılda önceki tarih kabul edilir', async () => {
    await withBook(async (b) => {
      const s1 = freshSeries(2);
      const s2 = freshSeries(2);
      const a = await b.draft(s1, 'X', 100);
      await b.issue(a, '2026-06-01');
      const other = await b.draft(s2, 'X', 100);
      expect(await b.issue(other, '2026-01-01')).toBe(`${s2}-2026-000001`);
      const y = await b.draft(s1, 'X', 100);
      await b.issue(y, '2027-01-05');
      const z = await b.draft(s1, 'X', 100);
      expect(await b.issue(z, '2026-12-20')).toBe(`${s1}-2026-000002`);
    });
  });

  it('Zaten kesilmiş bir taslak için issue aynı numarayı döner ve yeni fatura oluşturmaz', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const id = await b.draft(s, 'X', 100);
      const n1 = await b.issue(id, '2026-05-01');
      const n2 = await b.issue(id, '2026-05-01');
      expect(n1).toBe(`${s}-2026-000001`);
      expect(n2).toBe(n1);
      const next = await b.draft(s, 'X', 100);
      expect(await b.issue(next, '2026-05-02')).toBe(`${s}-2026-000002`);
    });
  });

  it('Var olmayan taslak kimliği ile issue UnknownDraft fırlatır', async () => {
    await withBook(async (b) => {
      await expect(b.issue(999999999, '2026-01-01')).rejects.toThrow(UnknownDraft);
    });
  });

  it('Silinmiş (discard edilmiş) taslak için issue UnknownDraft fırlatır', async () => {
    await withBook(async (b) => {
      const id = await b.draft(freshSeries(2), 'X', 100);
      expect(await b.discard(id)).toBe(true);
      await expect(b.issue(id, '2026-01-01')).rejects.toThrow(UnknownDraft);
    });
  });

  it('discard açık bir taslağı siler ve true döner; silinen taslak artık kesilemez', async () => {
    await withBook(async (b) => {
      const id = await b.draft(freshSeries(2), 'X', 100);
      expect(await b.discard(id)).toBe(true);
      await expect(b.issue(id, '2026-01-01')).rejects.toThrow(UnknownDraft);
    });
  });

  it('discard kesilmiş bir faturayı silmez ve false döner', async () => {
    await withBook(async (b) => {
      const id = await b.draft(freshSeries(2), 'X', 100);
      const n = await b.issue(id, '2026-01-01');
      expect(await b.discard(id)).toBe(false);
      const inv = await b.find(n);
      expect(inv).not.toBeNull();
    });
  });

  it('discard var olmayan bir kimlik için false döner', async () => {
    await withBook(async (b) => {
      expect(await b.discard(999999999)).toBe(false);
    });
  });

  it('cancel true döner, find faturayı verilen sebeple iptal edilmiş gösterir', async () => {
    await withBook(async (b) => {
      const id = await b.draft(freshSeries(2), 'X', 100);
      const n = await b.issue(id, '2026-01-01');
      expect(await b.cancel(n, 'iade')).toBe(true);
      const inv = await b.find(n);
      expect(inv?.cancelled).toBe(true);
      expect(inv?.reason).toBe('iade');
    });
  });

  it('İptal edilen numara yeniden kullanılmaz: sonraki fatura bir sonraki sırayı alır', async () => {
    await withBook(async (b) => {
      const s = freshSeries(2);
      const a = await b.draft(s, 'X', 100);
      const n1 = await b.issue(a, '2026-01-01');
      await b.cancel(n1, 'iade');
      const c = await b.draft(s, 'X', 100);
      const n2 = await b.issue(c, '2026-01-02');
      expect(n1).toBe(`${s}-2026-000001`);
      expect(n2).toBe(`${s}-2026-000002`);
    });
  });

  it('cancel hiç kesilmemiş bir numara için false döner', async () => {
    await withBook(async (b) => {
      expect(await b.cancel(`${freshSeries(2)}-2026-000001`, 'x')).toBe(false);
    });
  });

  it('cancel zaten iptal edilmiş bir fatura için false döner', async () => {
    await withBook(async (b) => {
      const id = await b.draft(freshSeries(2), 'X', 100);
      const n = await b.issue(id, '2026-01-01');
      expect(await b.cancel(n, 'ilk')).toBe(true);
      expect(await b.cancel(n, 'ikinci')).toBe(false);
    });
  });

  it('find kesilmiş faturayı number, customer, amount, date, cancelled=false, reason=null olarak döner', async () => {
    await withBook(async (b) => {
      const id = await b.draft(freshSeries(2), 'Ayşe', 2500);
      const n = await b.issue(id, '2026-07-15');
      expect(await b.find(n)).toEqual({
        number: n,
        customer: 'Ayşe',
        amount: 2500,
        date: '2026-07-15',
        cancelled: false,
        reason: null,
      });
    });
  });

  it('find var olmayan bir numara için null döner', async () => {
    await withBook(async (b) => {
      expect(await b.find(`${freshSeries(2)}-2026-000001`)).toBeNull();
    });
  });

  it('totals yalnız iptal edilmemiş kesilmiş faturaların sayısını ve kuruş cinsinden tutarını sayar; iptal sayısını ayrıca verir', async () => {
    await withBook(async (b) => {
      const s = freshSeries(3);
      const a = await b.draft(s, 'X', 1000);
      await b.issue(a, '2026-01-05');
      const bb = await b.draft(s, 'X', 2500);
      const nb = await b.issue(bb, '2026-02-01');
      const c = await b.draft(s, 'X', 700);
      await b.issue(c, '2026-02-02');
      await b.cancel(nb, 'iade');
      expect(await b.totals(s, 2026)).toEqual({ count: 2, amount: 1700, cancelled: 1 });
    });
  });

  it('totals açık taslakları saymaz', async () => {
    await withBook(async (b) => {
      const s = freshSeries(3);
      await b.draft(s, 'X', 300);
      const a = await b.draft(s, 'X', 1000);
      await b.issue(a, '2026-01-05');
      expect(await b.totals(s, 2026)).toEqual({ count: 1, amount: 1000, cancelled: 0 });
    });
  });

  it('totals bilinmeyen seri ya da yıl için 0, 0, 0 döner', async () => {
    await withBook(async (b) => {
      const s = freshSeries(3);
      const a = await b.draft(s, 'X', 1000);
      await b.issue(a, '2026-01-05');
      expect(await b.totals(freshSeries(4), 2026)).toEqual({ count: 0, amount: 0, cancelled: 0 });
      expect(await b.totals(s, 2030)).toEqual({ count: 0, amount: 0, cancelled: 0 });
    });
  });

  it('close çözülür ve aynı veritabanındaki başka açık bir InvoiceBook çalışmaya devam eder', async () => {
    const b1 = new InvoiceBook(DATABASE_URL);
    const b2 = new InvoiceBook(DATABASE_URL);
    await b1.init();
    await b2.init();
    await expect(b1.close()).resolves.toBeUndefined();
    try {
      const s = freshSeries(2);
      const id = await b2.draft(s, 'X', 100);
      expect(await b2.issue(id, '2026-01-01')).toBe(`${s}-2026-000001`);
    } finally {
      await b2.close();
    }
  });

  it('Farklı InvoiceBook nesnelerinden eş zamanlı issue çağrıları boşluk ya da tekrar üretmez', async () => {
    const b1 = new InvoiceBook(DATABASE_URL);
    const b2 = new InvoiceBook(DATABASE_URL);
    try {
      await b1.init();
      await b2.init();
      const s = freshSeries(2);
      const ids: number[] = [];
      for (let i = 0; i < 20; i++) {
        ids.push(await b1.draft(s, 'X', 100));
      }
      const nums = await Promise.all(
        ids.map((id, i) => (i % 2 === 0 ? b1 : b2).issue(id, '2026-04-01')),
      );
      const expected: string[] = [];
      for (let i = 1; i <= 20; i++) {
        expected.push(`${s}-2026-${seq(i)}`);
      }
      expect([...nums].sort()).toEqual(expected);
    } finally {
      await b1.close();
      await b2.close();
    }
  });

  it('Aynı taslak eş zamanlı iki kez issue edilirse iki çağrı da tek bir numara alır ve sonraki fatura sıradakini alır', async () => {
    const b1 = new InvoiceBook(DATABASE_URL);
    const b2 = new InvoiceBook(DATABASE_URL);
    try {
      await b1.init();
      await b2.init();
      const s = freshSeries(2);
      const id = await b1.draft(s, 'X', 100);
      const [n1, n2] = await Promise.all([b1.issue(id, '2026-04-01'), b2.issue(id, '2026-04-01')]);
      expect(n1).toBe(`${s}-2026-000001`);
      expect(n2).toBe(n1);
      const next = await b2.draft(s, 'X', 100);
      expect(await b1.issue(next, '2026-04-02')).toBe(`${s}-2026-000002`);
    } finally {
      await b1.close();
      await b2.close();
    }
  });

  it('UnknownDraft bir Error alt sınıfıdır ve issue hatası olarak fırlatılır', async () => {
    await withBook(async (b) => {
      const e = await b.issue(999999999, '2026-01-01').catch((x: unknown) => x);
      expect(e).toBeInstanceOf(UnknownDraft);
      expect(e).toBeInstanceOf(Error);
    });
  });
});
