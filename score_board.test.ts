import { describe, it, expect, afterEach } from 'vitest';
import pg from 'pg';
import { ScoreBoard } from './score_board';
import { DATABASE_URL } from './sandbox_services';

const opened: ScoreBoard[] = [];
let counter = 0;

function newBoardName(): string {
  counter += 1;
  return `board_${counter}`;
}

async function attach(board: string): Promise<ScoreBoard> {
  const b = new ScoreBoard(DATABASE_URL, board);
  opened.push(b);
  await b.init();
  return b;
}

async function seed(b: ScoreBoard, entries: [string, number][]): Promise<void> {
  for (const [p, s] of entries) {
    await b.submit(p, s);
  }
}

async function countBackends(probe: pg.Client): Promise<number> {
  const r = await probe.query(`SELECT count(*)::int AS n FROM pg_stat_activity WHERE datname = current_database()`);
  return Number(r.rows[0].n);
}

afterEach(async () => {
  for (const b of opened.splice(0)) {
    await b.close().catch(() => undefined);
  }
});

describe('modul ve kurulum', () => {
  it('score_board modülü ScoreBoard sınıfını dışa aktarır ve örnek oluşturulabilir', () => {
    expect(typeof ScoreBoard).toBe('function');
    const b = new ScoreBoard(DATABASE_URL, 'modul_test');
    opened.push(b);
    expect(b).toBeInstanceOf(ScoreBoard);
  });

  it('kurucuya verilen veritabanı adresi pg ile kullanılır: örnek init, submit ve best ile çalışır', async () => {
    const b = await attach(newBoardName());
    expect(await b.submit('ayse', 7)).toBe(true);
    expect(await b.best('ayse')).toBe(7);
  });

  it('init tabloları oluşturur ve birden fazla kez çağrılabilir', async () => {
    const b = await attach(newBoardName());
    await expect(b.init()).resolves.toBeUndefined();
    await b.init();
    expect(await b.submit('a', 1)).toBe(true);
    expect(await b.best('a')).toBe(1);
  });

  it('başka bir örnek tabloyu oluşturduktan sonra yeni örnekte init hata vermeden çalışır', async () => {
    const name = newBoardName();
    const a = await attach(name);
    await a.submit('a', 4);
    const b = await attach(name);
    expect(await b.best('a')).toBe(4);
  });
});

describe('board izolasyonu ve reset', () => {
  it('farklı board\'lardaki veriler birbirinden bağımsızdır', async () => {
    const x = await attach(newBoardName());
    const y = await attach(newBoardName());
    await x.submit('p', 5);
    expect(await y.best('p')).toBeNull();
    expect(await y.submit('p', 3)).toBe(true);
    expect(await x.best('p')).toBe(5);
    expect(await y.best('p')).toBe(3);
  });

  it('reset yalnız kendi board\'unun skorlarını siler, diğer board\'a dokunmaz', async () => {
    const x = await attach(newBoardName());
    const y = await attach(newBoardName());
    await x.submit('p', 5);
    await y.submit('q', 4);
    await x.reset();
    expect(await x.best('p')).toBeNull();
    expect(await y.best('q')).toBe(4);
  });

  it('reset bu board\'un tüm skorlarını siler', async () => {
    const x = await attach(newBoardName());
    await seed(x, [['a', 5], ['b', 3]]);
    await x.reset();
    expect(await x.top(10)).toEqual([]);
  });
});

describe('submit', () => {
  it('ilk skor true döner ve best ile okunur', async () => {
    const b = await attach(newBoardName());
    expect(await b.submit('ali', 12)).toBe(true);
    expect(await b.best('ali')).toBe(12);
  });

  it('önceki skordan kesin büyük skor true döner ve best yeni skoru verir', async () => {
    const b = await attach(newBoardName());
    await b.submit('ali', 12);
    expect(await b.submit('ali', 13)).toBe(true);
    expect(await b.best('ali')).toBe(13);
  });

  it('eşit skor false döner ve saklanan skor değişmez', async () => {
    const b = await attach(newBoardName());
    await b.submit('ali', 12);
    expect(await b.submit('ali', 12)).toBe(false);
    expect(await b.best('ali')).toBe(12);
  });

  it('düşük skor false döner ve saklanan skor değişmez', async () => {
    const b = await attach(newBoardName());
    await b.submit('ali', 12);
    expect(await b.submit('ali', 11)).toBe(false);
    expect(await b.best('ali')).toBe(12);
  });

  it('0 geçerli bir skordur ve kabul edilir', async () => {
    const b = await attach(newBoardName());
    expect(await b.submit('p', 0)).toBe(true);
    expect(await b.best('p')).toBe(0);
    expect(await b.submit('p', 0)).toBe(false);
  });

  it('negatif skor RangeError ile reddedilir', async () => {
    const b = await attach(newBoardName());
    await expect(b.submit('p', -1)).rejects.toThrow(RangeError);
  });

  it('ondalıklı skor RangeError ile reddedilir', async () => {
    const b = await attach(newBoardName());
    await expect(b.submit('p', 1.5)).rejects.toThrow(RangeError);
  });

  it('NaN skor RangeError ile reddedilir', async () => {
    const b = await attach(newBoardName());
    await expect(b.submit('p', NaN)).rejects.toThrow(RangeError);
  });

  it('Infinity skor RangeError ile reddedilir', async () => {
    const b = await attach(newBoardName());
    await expect(b.submit('p', Infinity)).rejects.toThrow(RangeError);
  });

  it('sayı olmayan skor RangeError ile reddedilir', async () => {
    const b = await attach(newBoardName());
    await expect(b.submit('p', '5' as unknown as number)).rejects.toThrow(RangeError);
  });

  it('boş (\'\') oyuncu adı RangeError ile reddedilir', async () => {
    const b = await attach(newBoardName());
    await expect(b.submit('', 5)).rejects.toThrow(RangeError);
  });

  it('reddedilen gönderim hiçbir kayıt oluşturmaz', async () => {
    const b = await attach(newBoardName());
    await expect(b.submit('p', -1)).rejects.toBeInstanceOf(RangeError);
    expect(await b.best('p')).toBeNull();
  });

  it('iki örnekten aynı anda gelen gönderimlerde saklanan skor gönderilenlerin en büyüğüdür', async () => {
    const name = newBoardName();
    const a = await attach(name);
    const c = await attach(name);
    const scores = [3, 9, 5, 7, 1];
    await Promise.all(scores.map((s, i) => (i % 2 === 1 ? a : c).submit('p', s)));
    expect(await a.best('p')).toBe(9);
    expect(await c.best('p')).toBe(9);
  });

  it('tek örnekte eşzamanlı çok sayıda gönderimde saklanan skor en büyüktür', async () => {
    const b = await attach(newBoardName());
    const jobs: Promise<boolean>[] = [];
    for (let i = 0; i < 20; i += 1) {
      jobs.push(b.submit('p', ((i * 7) % 20) + 1));
    }
    await Promise.all(jobs);
    expect(await b.best('p')).toBe(20);
  });

  it('bir örnekte yapılan gönderim diğer örnekte görünür', async () => {
    const name = newBoardName();
    const a = await attach(name);
    const c = await attach(name);
    await a.submit('p', 2);
    expect(await c.best('p')).toBe(2);
    await c.submit('p', 6);
    expect(await a.best('p')).toBe(6);
  });
});

describe('best', () => {
  it('skoru olmayan oyuncu için best null döner', async () => {
    const b = await attach(newBoardName());
    expect(await b.best('yok')).toBeNull();
  });
});

describe('top', () => {
  it('top(n) en fazla n kayıt döner ve skor yüksekten düşüğe sıralanır', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 9], ['b', 7], ['c', 5], ['d', 3], ['e', 1]]);
    const rows = await b.top(3);
    expect(rows.map((r) => r.player)).toEqual(['a', 'b', 'c']);
    expect(rows.map((r) => r.score)).toEqual([9, 7, 5]);
  });

  it('top(n) n kayıttan fazla varsa hepsini döner', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 4], ['b', 2]]);
    expect(await b.top(10)).toHaveLength(2);
  });

  it('top(1) yalnız en yüksek skorlu kaydı döner', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 9], ['b', 7]]);
    expect(await b.top(1)).toEqual([{ player: 'a', score: 9, rank: 1 }]);
  });

  it('eşit skorda önce o skora daha önce ulaşan oyuncu gelir', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['p1', 10], ['p2', 10]]);
    expect((await b.top(5)).map((r) => r.player)).toEqual(['p1', 'p2']);
  });

  it('eşit skorda önce ulaşan ters kayıt sırasında da önce gelir', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['p2', 10], ['p1', 10]]);
    expect((await b.top(5)).map((r) => r.player)).toEqual(['p2', 'p1']);
  });

  it('skorunu sonradan yükselten oyuncu o skora daha geç ulaşmış sayılır', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['p1', 10], ['p2', 10], ['p2', 11], ['p1', 11]]);
    expect((await b.top(5)).map((r) => r.player)).toEqual(['p2', 'p1']);
  });

  it('top rank yarışma sıralamasıdır: 10, 8, 8, 5 skorları 1, 2, 2, 4 rank alır', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 10], ['b', 8], ['c', 8], ['d', 5]]);
    expect((await b.top(4)).map((r) => r.rank)).toEqual([1, 2, 2, 4]);
  });

  it('eşit en yüksek skorlar aynı rank alır ve sonraki rank atlanır', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 10], ['b', 10], ['c', 7]]);
    expect((await b.top(3)).map((r) => r.rank)).toEqual([1, 1, 3]);
  });

  it('eşit skorlu kayıtlar kayıt sırasına göre sıralanır: aynı milisaniyede gelen iki gönderim doğru sıralanır', async () => {
    const b = await attach(newBoardName());
    await b.submit('x', 4);
    await b.submit('y', 4);
    await b.submit('z', 4);
    expect((await b.top(3)).map((r) => r.player)).toEqual(['x', 'y', 'z']);
  });
});

describe('rankOf', () => {
  it('rankOf top ile aynı yarışma sıralamasını döner', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 10], ['b', 8], ['c', 8], ['d', 5]]);
    expect(await b.rankOf('a')).toBe(1);
    expect(await b.rankOf('b')).toBe(2);
    expect(await b.rankOf('c')).toBe(2);
    expect(await b.rankOf('d')).toBe(4);
  });

  it('skoru olmayan oyuncu için rankOf null döner', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 10]]);
    expect(await b.rankOf('yok')).toBeNull();
  });
});

describe('remove', () => {
  it('silinen oyuncu için remove true döner ve oyuncu artık skorsuz olur', async () => {
    const b = await attach(newBoardName());
    await seed(b, [['a', 5]]);
    expect(await b.remove('a')).toBe(true);
    expect(await b.best('a')).toBeNull();
    expect(await b.rankOf('a')).toBeNull();
  });

  it('skoru olmayan oyuncu için remove false döner', async () => {
    const b = await attach(newBoardName());
    expect(await b.remove('ghost')).toBe(false);
  });
});

describe('close', () => {
  it('close örneğin açtığı veritabanı bağlantılarını kapatır', async () => {
    const probe = new pg.Client({ connectionString: DATABASE_URL });
    await probe.connect();
    try {
      const before = await countBackends(probe);
      const b = await attach(newBoardName());
      await b.submit('p', 1);
      expect(await countBackends(probe)).toBeGreaterThan(before);
      await b.close();
      for (let i = 0; i < 50; i += 1) {
        if ((await countBackends(probe)) <= before) break;
        await new Promise((resolve) => setTimeout(resolve, 100));
      }
      expect(await countBackends(probe)).toBeLessThanOrEqual(before);
    } finally {
      await probe.end();
    }
  });
});
