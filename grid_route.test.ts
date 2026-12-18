import { describe, it, expect } from 'vitest';
import { shortestRoute, reachableWithin, GridError } from './grid_route';

function costOf(ch: string): number {
  return /^[1-9]$/.test(ch) ? Number(ch) : 1;
}

function routeCost(grid: string[], path: [number, number][]): number {
  let total = 0;
  for (let i = 1; i < path.length; i++) {
    const [r0, c0] = path[i - 1];
    const [r1, c1] = path[i];
    expect(r1).toBeGreaterThanOrEqual(0);
    expect(r1).toBeLessThan(grid.length);
    expect(c1).toBeGreaterThanOrEqual(0);
    expect(c1).toBeLessThan(grid[0].length);
    const ch = grid[r1][c1];
    expect(ch).not.toBe('#');
    if (Math.abs(r0 - r1) + Math.abs(c0 - c1) === 1) {
      total += costOf(ch);
    } else {
      const from = grid[r0][c0];
      expect(from).toMatch(/^[a-z]$/);
      expect(ch).toBe(from);
      total += 1;
    }
  }
  return total;
}

describe('shortestRoute', () => {
  it('örnek S.9E .#.. .... haritasında en ucuz yolun maliyeti 7 olur', () => {
    const r = shortestRoute(['S.9E', '.#..', '....']);
    expect(r).not.toBeNull();
    expect(r?.cost).toBe(7);
  });

  it('döndürülen yolun ilk hücresi S, son hücresi E, her adım dört yönlü komşuluktur ve yolun maliyeti cost değerine eşittir', () => {
    const grid = ['S.9E', '.#..', '....'];
    const r = shortestRoute(grid);
    expect(r).not.toBeNull();
    const path = r!.path;
    expect(path[0]).toEqual([0, 0]);
    expect(path[path.length - 1]).toEqual([0, 3]);
    expect(routeCost(grid, path)).toBe(r!.cost);
  });

  it('hücre 9 ile S9E haritasında 9 rakamının giriş maliyeti 9, E girişi 1 ve toplam maliyet 10 olur', () => {
    const r = shortestRoute(['S9E']);
    expect(r?.cost).toBe(10);
  });

  it('hücre 1 ile S1E haritasında toplam maliyet 2 olur', () => {
    const r = shortestRoute(['S1E']);
    expect(r?.cost).toBe(2);
  });

  it('SE haritasında S hücresinin bedeli ödenmez ve toplam maliyet 1 olur', () => {
    const r = shortestRoute(['SE']);
    expect(r?.cost).toBe(1);
    expect(r?.path).toEqual([[0, 0], [0, 1]]);
  });

  it('S.E haritasında nokta hücresi 1 maliyetlidir ve toplam maliyet 2 olur', () => {
    const r = shortestRoute(['S.E']);
    expect(r?.cost).toBe(2);
  });

  it('duvar hücresine girilemez; S#E haritasında shortestRoute null döner', () => {
    expect(shortestRoute(['S#E'])).toBeNull();
  });

  it('yalnız dört yön vardır; S# ve #E haritasında köşegen geçiş yapılmaz ve sonuç null olur', () => {
    expect(shortestRoute(['S#', '#E'])).toBeNull();
  });

  it('duvarın etrafından dolaşan yol bulunur; S#. ve ..E haritasında maliyet 3 olur', () => {
    const grid = ['S#.', '..E'];
    const r = shortestRoute(grid);
    expect(r?.cost).toBe(3);
    expect(routeCost(grid, r!.path)).toBe(3);
  });

  it('portal ile Sa# ##a ..E haritasında maliyet 3 olur ve yol [0,1] ile [1,2] hücrelerini art arda içerir', () => {
    const grid = ['Sa#', '##a', '..E'];
    const r = shortestRoute(grid);
    expect(r?.cost).toBe(3);
    const path = r!.path;
    const i = path.findIndex((p) => p[0] === 0 && p[1] === 1);
    expect(i).toBeGreaterThanOrEqual(0);
    expect(path[i + 1]).toEqual([1, 2]);
    expect(routeCost(grid, path)).toBe(3);
  });

  it('eşit maliyetli iki yoldan biri dönebilir; S. ve .E haritasında maliyet 2 ve yol geçerlidir', () => {
    const grid = ['S.', '.E'];
    const r = shortestRoute(grid);
    expect(r?.cost).toBe(2);
    expect(routeCost(grid, r!.path)).toBe(2);
  });

  it('200x200 açık haritada S köşesinden E köşesine maliyet 398 ve 399 hücrelik yol bulunur', () => {
    const rows: string[] = [];
    for (let r = 0; r < 200; r++) {
      let row = '';
      for (let c = 0; c < 200; c++) {
        if (r === 0 && c === 0) row += 'S';
        else if (r === 199 && c === 199) row += 'E';
        else row += '.';
      }
      rows.push(row);
    }
    const r = shortestRoute(rows);
    expect(r?.cost).toBe(398);
    expect(r?.path.length).toBe(399);
  });
});

describe('reachableWithin', () => {
  it('budget 0 iken yalnız S sayılır; S.E haritasında sonuç 1 olur', () => {
    expect(reachableWithin(['S.E'], 0)).toBe(1);
  });

  it('budget 1 iken S ve bitişik nokta hücresi sayılır; S.E haritasında sonuç 2 olur', () => {
    expect(reachableWithin(['S.E'], 1)).toBe(2);
  });

  it('budget 2 iken E de sayılır; S.E haritasında sonuç 3 olur', () => {
    expect(reachableWithin(['S.E'], 2)).toBe(3);
  });

  it('maliyeti tam budget değerine eşit olan hücre dahil edilir; S9E budget 9 için sonuç 2 olur', () => {
    expect(reachableWithin(['S9E'], 9)).toBe(2);
  });

  it('maliyeti budget değerini bir aşan hücre dahil edilmez; S9E budget 8 için sonuç 1 olur', () => {
    expect(reachableWithin(['S9E'], 8)).toBe(1);
  });

  it('S9E haritasında budget 10 için E dahil sonuç 3 olur', () => {
    expect(reachableWithin(['S9E'], 10)).toBe(3);
  });

  it('duvarlar sayılmaz; S#E haritasında budget 100 için sonuç 1 olur', () => {
    expect(reachableWithin(['S#E'], 100)).toBe(1);
  });

  it('portal eşi sayılır; Sa# ##a ..E haritasında budget 2 için sonuç 3, budget 3 için sonuç 4 olur', () => {
    const grid = ['Sa#', '##a', '..E'];
    expect(reachableWithin(grid, 2)).toBe(3);
    expect(reachableWithin(grid, 3)).toBe(4);
  });

  it('farklı hücreler bir kez sayılır; Sa# ##a ..E haritasında budget 100 için sonuç 6 olur', () => {
    expect(reachableWithin(['Sa#', '##a', '..E'], 100)).toBe(6);
  });

  it('açık 3x3 haritada budget 100 için sonuç 9 olur', () => {
    expect(reachableWithin(['S..', '...', '..E'], 100)).toBe(9);
  });

  it('örnek haritada budget 6 için 9, budget 7 için 10 ve budget 10 için 11 sonucu döner', () => {
    const grid = ['S.9E', '.#..', '....'];
    expect(reachableWithin(grid, 6)).toBe(9);
    expect(reachableWithin(grid, 7)).toBe(10);
    expect(reachableWithin(grid, 10)).toBe(11);
  });
});

describe('GridError', () => {
  it('satır uzunlukları farklıysa iki fonksiyon da GridError fırlatır', () => {
    expect(() => shortestRoute(['S...', '..E'])).toThrow(GridError);
    expect(() => reachableWithin(['S...', '..E'], 5)).toThrow(GridError);
  });

  it('boş harita için iki fonksiyon da GridError fırlatır', () => {
    expect(() => shortestRoute([])).toThrow(GridError);
    expect(() => reachableWithin([], 5)).toThrow(GridError);
  });

  it('S hiç yoksa iki fonksiyon da GridError fırlatır', () => {
    expect(() => shortestRoute(['..E'])).toThrow(GridError);
    expect(() => reachableWithin(['..E'], 5)).toThrow(GridError);
  });

  it('E hiç yoksa iki fonksiyon da GridError fırlatır', () => {
    expect(() => shortestRoute(['S..'])).toThrow(GridError);
    expect(() => reachableWithin(['S..'], 5)).toThrow(GridError);
  });

  it('birden fazla S varsa GridError fırlatılır', () => {
    expect(() => shortestRoute(['SSE'])).toThrow(GridError);
    expect(() => reachableWithin(['SSE'], 5)).toThrow(GridError);
  });

  it('birden fazla E varsa GridError fırlatılır', () => {
    expect(() => shortestRoute(['SEE'])).toThrow(GridError);
    expect(() => reachableWithin(['SEE'], 5)).toThrow(GridError);
  });

  it('tanınmayan karakter ? için GridError fırlatılır', () => {
    expect(() => shortestRoute(['S?E'])).toThrow(GridError);
    expect(() => reachableWithin(['S?E'], 5)).toThrow(GridError);
  });

  it('büyük harf X tanınmayan karakterdir ve GridError fırlatır', () => {
    expect(() => shortestRoute(['SXE'])).toThrow(GridError);
    expect(() => reachableWithin(['SXE'], 5)).toThrow(GridError);
  });

  it('bir portal harfi yalnız bir kez geçiyorsa GridError fırlatılır', () => {
    expect(() => shortestRoute(['Sa.E'])).toThrow(GridError);
    expect(() => reachableWithin(['Sa.E'], 5)).toThrow(GridError);
  });

  it('bir portal harfi üç kez geçiyorsa GridError fırlatılır', () => {
    expect(() => shortestRoute(['SaaaE'])).toThrow(GridError);
    expect(() => reachableWithin(['SaaaE'], 5)).toThrow(GridError);
  });

  it('GridError sınıfı Error sınıfının alt sınıfıdır', () => {
    expect(new GridError('x')).toBeInstanceOf(Error);
  });
});
