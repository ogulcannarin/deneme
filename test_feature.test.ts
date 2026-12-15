import { describe, it, expect } from 'vitest';
import { getPath } from './path_get';

describe('değer okuma', () => {
  it('nokta ile ayrılmış anahtarlar iç içe değeri döndürür', () => {
    expect(getPath({ a: { b: { c: 5 } } }, 'a.b.c')).toBe(5);
  });

  it('anahtarlar ve dizi indeksleri birlikte zincirlenir: a.b[0].c', () => {
    expect(getPath({ a: { b: [{ c: 'x' }] } }, 'a.b[0].c')).toBe('x');
  });

  it('yol [0] ile başlayabilir ve dizinin ilk elemanını döndürür', () => {
    expect(getPath([7, 8], '[0]')).toBe(7);
  });

  it('bir anahtardan sonra birden fazla [n] art arda uygulanır', () => {
    expect(getPath({ a: [[1, 2], [3, 4]] }, 'a[1][0]')).toBe(3);
  });

  it('çok basamaklı indeks [10] baş sıfırsız olarak okunur', () => {
    const arr = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10];
    expect(getPath(arr, '[10]')).toBe(10);
  });

  it('anahtarlarda harf, rakam, _ ve $ kullanılabilir', () => {
    expect(getPath({ _x$1: 3 }, '_x$1')).toBe(3);
    expect(getPath({ a1: 2 }, 'a1')).toBe(2);
  });

  it('son değer 0 ise olduğu gibi 0 döner', () => {
    expect(getPath({ a: 0 }, 'a')).toBe(0);
  });

  it('son değer null ise null döner', () => {
    expect(getPath({ a: null }, 'a')).toBe(null);
  });

  it('indeks uzunluk-1 ise eleman döner, uzunluğa eşitse undefined döner', () => {
    expect(getPath([1, 2], '[1]')).toBe(2);
    expect(getPath([1, 2], '[2]')).toBe(undefined);
  });

  it('boş dizide [0] undefined döner', () => {
    expect(getPath([], '[0]')).toBe(undefined);
  });
});

describe('eksik değer', () => {
  it('olmayan anahtar undefined döner', () => {
    expect(getPath({ a: { b: 1 } }, 'a.x')).toBe(undefined);
  });

  it('undefined üzerinde ilerlemek undefined döner', () => {
    expect(getPath({ a: undefined }, 'a.b')).toBe(undefined);
  });

  it('null üzerinde ilerlemek undefined döner', () => {
    expect(getPath({ a: null }, 'a.b')).toBe(undefined);
  });

  it('dizi olmayan nesneye indeks uygulamak undefined döner', () => {
    expect(getPath({ a: { 0: 'x' } }, 'a[0]')).toBe(undefined);
  });

  it('dizi olmayan string üzerinde indeks undefined döner', () => {
    expect(getPath({ a: 'abc' }, 'a[0]')).toBe(undefined);
  });

  it('primitif kök üzerinde anahtar undefined döner', () => {
    expect(getPath(5, 'a')).toBe(undefined);
  });

  it('null kök üzerinde yol undefined döner', () => {
    expect(getPath(null, 'a')).toBe(undefined);
  });
});

describe('hatalı yol', () => {
  it('boş yol RangeError fırlatır', () => {
    expect(() => getPath({}, '')).toThrow(RangeError);
  });

  it('boş anahtar RangeError fırlatır: başta nokta, ardışık nokta, sonda nokta', () => {
    expect(() => getPath({ a: 1 }, '.a')).toThrow(RangeError);
    expect(() => getPath({ a: { b: 1 } }, 'a..b')).toThrow(RangeError);
    expect(() => getPath({ a: 1 }, 'a.')).toThrow(RangeError);
  });

  it('negatif indeks [-1] RangeError fırlatır', () => {
    expect(() => getPath([1, 2], '[-1]')).toThrow(RangeError);
  });

  it('baş sıfırlı indeks [01] RangeError fırlatır', () => {
    expect(() => getPath([1, 2], '[01]')).toThrow(RangeError);
  });

  it('sayı olmayan indeks [a] RangeError fırlatır', () => {
    expect(() => getPath({ a: [1] }, 'a[a]')).toThrow(RangeError);
  });

  it('kapanmamış [ RangeError fırlatır', () => {
    expect(() => getPath({ a: [1] }, 'a[0')).toThrow(RangeError);
    expect(() => getPath({ a: [1] }, 'a[')).toThrow(RangeError);
  });
});
