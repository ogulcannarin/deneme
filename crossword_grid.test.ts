import { describe, it, expect } from 'vitest';
import { findSlots, placeWord, solve } from './crossword_grid';

describe('yuvalar', () => {
  it('Örnek ızgara [..#, ...] için dört yuva numara, yön, satır, sütun, uzunluk ve pattern ile döner', () => {
    expect(findSlots(['..#', '...'])).toEqual([
      { number: 1, direction: 'across', row: 0, col: 0, length: 2, pattern: '..' },
      { number: 3, direction: 'across', row: 1, col: 0, length: 3, pattern: '...' },
      { number: 1, direction: 'down', row: 0, col: 0, length: 2, pattern: '..' },
      { number: 2, direction: 'down', row: 0, col: 1, length: 2, pattern: '..' },
    ]);
  });

  it('Tek kare yuva değildir: .#. ve # ızgaralarında findSlots boş dizi döner', () => {
    expect(findSlots(['.#.'])).toEqual([]);
    expect(findSlots(['#'])).toEqual([]);
  });

  it('En az iki karelik dizi yuvadır: ..# ızgarasında yalnız across 1 (uzunluk 2, pattern ..) bulunur', () => {
    expect(findSlots(['..#'])).toEqual([
      { number: 1, direction: 'across', row: 0, col: 0, length: 2, pattern: '..' },
    ]);
  });

  it('Siyah kare yuvayı böler: ..#.. ızgarasında across 1 sütun 0 ve across 2 sütun 3, ikisi de uzunluk 2', () => {
    expect(findSlots(['..#..'])).toEqual([
      { number: 1, direction: 'across', row: 0, col: 0, length: 2, pattern: '..' },
      { number: 2, direction: 'across', row: 0, col: 3, length: 2, pattern: '..' },
    ]);
  });

  it('Yuva en uzun kesintisiz dizidir: .... ızgarasında tek across yuvası uzunluk 4 ve pattern .... ile döner', () => {
    expect(findSlots(['....'])).toEqual([
      { number: 1, direction: 'across', row: 0, col: 0, length: 4, pattern: '....' },
    ]);
  });

  it('Pattern içeriği gösterir: A.B ızgarasında across 1 uzunluk 3 ve pattern A.B ile döner', () => {
    expect(findSlots(['A.B'])).toEqual([
      { number: 1, direction: 'across', row: 0, col: 0, length: 3, pattern: 'A.B' },
    ]);
  });

  it('Numara yalnız yuva başlayan karelere verilir: #. ve .. ızgarasında across 2 (satır 1, sütun 0) ve down 1 (satır 0, sütun 1)', () => {
    expect(findSlots(['#.', '..'])).toEqual([
      { number: 2, direction: 'across', row: 1, col: 0, length: 2, pattern: '..' },
      { number: 1, direction: 'down', row: 0, col: 1, length: 2, pattern: '..' },
    ]);
  });

  it('Aynı karede başlayan across ve down yuvalar aynı numarayı paylaşır: .. ve .. için across numaraları 1 ve 3, down numaraları 1 ve 2', () => {
    const slots = findSlots(['..', '..']);
    expect(slots.filter((s) => s.direction === 'across').map((s) => s.number)).toEqual([1, 3]);
    expect(slots.filter((s) => s.direction === 'down').map((s) => s.number)).toEqual([1, 2]);
  });

  it('findSlots önce bütün across yuvalarını, sonra down yuvalarını numara sırasıyla verir: .. ve .. için yön sırası across, across, down, down', () => {
    const slots = findSlots(['..', '..']);
    expect(slots.map((s) => s.direction)).toEqual(['across', 'across', 'down', 'down']);
    expect(slots.map((s) => s.number)).toEqual([1, 3, 1, 2]);
  });

  it('Boş dizi, boş satır, farklı uzunluklu satır ve geçersiz karakter içeren ızgara findSlots için RangeError fırlatır', () => {
    expect(() => findSlots([])).toThrow(RangeError);
    expect(() => findSlots([''])).toThrow(RangeError);
    expect(() => findSlots(['..', '.'])).toThrow(RangeError);
    expect(() => findSlots(['.a'])).toThrow(RangeError);
    expect(() => findSlots(['.?'])).toThrow(RangeError);
  });

  it('Aynı geçersiz ızgaralar placeWord ve solve için de RangeError fırlatır', () => {
    expect(() => placeWord([], 1, 'across', 'AB')).toThrow(RangeError);
    expect(() => placeWord([''], 1, 'across', 'AB')).toThrow(RangeError);
    expect(() => placeWord(['..', '.'], 1, 'across', 'AB')).toThrow(RangeError);
    expect(() => placeWord(['.a'], 1, 'across', 'AB')).toThrow(RangeError);
    expect(() => solve([], ['AB'])).toThrow(RangeError);
    expect(() => solve([''], ['AB'])).toThrow(RangeError);
    expect(() => solve(['..', '.'], ['AB'])).toThrow(RangeError);
    expect(() => solve(['.?'], ['AB'])).toThrow(RangeError);
  });
});

describe('placeWord', () => {
  it('placeWord sağa yuvaya kelimeyi yazar: ..# ve ... için across 3 ile XYZ sonucu ..# ve XYZ', () => {
    expect(placeWord(['..#', '...'], 3, 'across', 'XYZ')).toEqual(['..#', 'XYZ']);
  });

  it('placeWord aşağı yuvaya kelimeyi yazar: ..# ve ... için down 2 ile QR sonucu .Q# ve .R.', () => {
    expect(placeWord(['..#', '...'], 2, 'down', 'QR')).toEqual(['.Q#', '.R.']);
  });

  it('placeWord giriş ızgarasını değiştirmez ve yeni bir dizi döner', () => {
    const g = ['..#', '...'];
    const out = placeWord(g, 3, 'across', 'XYZ');
    expect(out).toEqual(['..#', 'XYZ']);
    expect(out).not.toBe(g);
    expect(g).toEqual(['..#', '...']);
  });

  it('Yazılı harfle aynı harf çelişki sayılmaz: A. için across 1 ile AB sonucu AB', () => {
    expect(placeWord(['A.'], 1, 'across', 'AB')).toEqual(['AB']);
  });

  it('Yazılı harfle farklı harf çelişkidir: A. için across 1 ile BC RangeError fırlatır', () => {
    expect(() => placeWord(['A.'], 1, 'across', 'BC')).toThrow(RangeError);
  });

  it('Kelime uzunluğu yuva uzunluğundan farklıysa placeWord RangeError fırlatır: .. için ABC ve A', () => {
    expect(() => placeWord(['..'], 1, 'across', 'ABC')).toThrow(RangeError);
    expect(() => placeWord(['..'], 1, 'across', 'A')).toThrow(RangeError);
  });

  it('Kelimede yalnız A-Z dışında karakter varsa placeWord RangeError fırlatır: .. için ab, A1 ve A.', () => {
    expect(() => placeWord(['..'], 1, 'across', 'ab')).toThrow(RangeError);
    expect(() => placeWord(['..'], 1, 'across', 'A1')).toThrow(RangeError);
    expect(() => placeWord(['..'], 1, 'across', 'A.')).toThrow(RangeError);
  });

  it('Var olmayan yuva numarası ya da yönü için placeWord RangeError fırlatır: ..# ve ... için across 2 ve down 3', () => {
    expect(() => placeWord(['..#', '...'], 2, 'across', 'AB')).toThrow(RangeError);
    expect(() => placeWord(['..#', '...'], 3, 'down', 'AB')).toThrow(RangeError);
  });
});

describe('solve', () => {
  it('solve her yuvayı listedeki farklı bir kelimeyle doldurur: .. ve .. için AB, CD, AC, BD listesinde sonuç dört yuvada AB, AC, BD, CD kelimelerini kullanır', () => {
    const words = ['AB', 'CD', 'AC', 'BD'];
    const r = solve(['..', '..'], words);
    expect(r).not.toBeNull();
    const pats = findSlots(r as string[]).map((s) => s.pattern);
    expect(pats.every((p) => words.includes(p))).toBe(true);
    expect(pats.slice().sort()).toEqual(['AB', 'AC', 'BD', 'CD']);
  });

  it('Listede kullanılmayan kelime olabilir: A. ile AB ve CD listesi için sonuç AB', () => {
    expect(solve(['A.'], ['AB', 'CD'])).toEqual(['AB']);
  });

  it('Yeterli farklı kelime yoksa solve null döner: .. ve .. ile AB, AC', () => {
    expect(solve(['..', '..'], ['AB', 'AC'])).toBeNull();
  });

  it('Aynı kelime iki kez listelenirse iki yuvada kullanılabilir: .. ve .. ile dört AA sonucu AA ve AA', () => {
    expect(solve(['..', '..'], ['AA', 'AA', 'AA', 'AA'])).toEqual(['AA', 'AA']);
  });

  it('Her listedeki öğe en çok bir kez kullanılır: .. ve .. ile üç AA için solve null döner', () => {
    expect(solve(['..', '..'], ['AA', 'AA', 'AA'])).toBeNull();
  });

  it('Baştan dolu yuva listedeki bir kelimeyi kullanır: AB ve .. ile AB, CD, AC, BD listesi için sonuç AB ve CD', () => {
    expect(solve(['AB', '..'], ['AB', 'CD', 'AC', 'BD'])).toEqual(['AB', 'CD']);
  });

  it('Yazılı harfler değişmez ve yuvaya girmeyen kareler kalır: A.# ve ..# ile sonuçta (0,0) A, (0,2) #, (1,2) # ve boş kare kalmaz', () => {
    const r = solve(['A.#', '..#'], ['AB', 'CD', 'AC', 'BD']);
    expect(r).not.toBeNull();
    const g = r as string[];
    expect(g[0][0]).toBe('A');
    expect(g[0][2]).toBe('#');
    expect(g[1][2]).toBe('#');
    expect(g.join('')).not.toContain('.');
  });

  it('Çözüm yoksa solve null döner: ... ile AB ve CD (uzunluk tutmuyor)', () => {
    expect(solve(['...'], ['AB', 'CD'])).toBeNull();
  });

  it('Yazılı harfle çelişen yuva için solve null döner: A. ile BC', () => {
    expect(solve(['A.'], ['BC'])).toBeNull();
  });

  it('solve giriş ızgarasını ve kelime listesini değiştirmez', () => {
    const rows = ['..', '..'];
    const words = ['AB', 'CD', 'AC', 'BD'];
    const r = solve(rows, words);
    expect(r).not.toBeNull();
    expect(rows).toEqual(['..', '..']);
    expect(words).toEqual(['AB', 'CD', 'AC', 'BD']);
  });

  it('Örnek ..# ve ... için XYZ, PQ, PX, QY listesiyle solve sonucu PQ# ve XYZ olur', () => {
    expect(solve(['..#', '...'], ['XYZ', 'PQ', 'PX', 'QY'])).toEqual(['PQ#', 'XYZ']);
  });

  it('3x3 açık ızgara ve 300 kelimelik listede solve birkaç saniye içinde geçerli bir çözüm verir: her yuva listedeki farklı bir kelimedir', () => {
    const planted = ['ABC', 'DEF', 'GHI', 'ADG', 'BEH', 'CFI'];
    const fillers: string[] = [];
    for (let i = 0; i < 300; i++) {
      fillers.push('Z' + String.fromCharCode(65 + Math.floor(i / 26)) + String.fromCharCode(65 + (i % 26)));
    }
    const words = planted.concat(fillers);
    const r = solve(['...', '...', '...'], words);
    expect(r).not.toBeNull();
    const g = r as string[];
    expect(g.join('')).not.toContain('.');
    const pats = findSlots(g).map((s) => s.pattern);
    expect(pats).toHaveLength(6);
    expect(new Set(pats).size).toBe(6);
    expect(pats.every((p) => words.includes(p))).toBe(true);
  });
});
