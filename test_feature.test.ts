import { describe, it, expect } from 'vitest';
import { encode, decode } from './run_length';

describe('encode', () => {
  it('"aaabcc" girdisi "3a1b2c" koduna çevrilir', () => {
    expect(encode('aaabcc')).toBe('3a1b2c');
  });

  it('tek tekrarlanmayan karakterler her biri "1" sayısıyla kodlanır: "abc" -> "1a1b1c"', () => {
    expect(encode('abc')).toBe('1a1b1c');
  });

  it('boş dize girdisi boş dize döndürür', () => {
    expect(encode('')).toBe('');
  });

  it('bir Unicode kod noktası bir karakter sayılır: "😀😀a" -> "2😀1a"', () => {
    expect(encode('😀😀a')).toBe('2😀1a');
  });

  it('girdide 0 rakamı varsa RangeError fırlatılır', () => {
    expect(() => encode('a0')).toThrow(RangeError);
  });

  it('girdide 9 rakamı varsa RangeError fırlatılır', () => {
    expect(() => encode('9a')).toThrow(RangeError);
  });

  it('girdinin ortasındaki rakam da RangeError fırlatır: "ab3c"', () => {
    expect(() => encode('ab3c')).toThrow(RangeError);
  });
});

describe('decode', () => {
  it('"3a1b2c" kodu "aaabcc" metnine açılır', () => {
    expect(decode('3a1b2c')).toBe('aaabcc');
  });

  it('boş kod boş dize döndürür', () => {
    expect(decode('')).toBe('');
  });

  it('sayı ile Unicode kod noktası çiftinde sayı kadar kopya üretilir: "2😀" -> "😀😀"', () => {
    expect(decode('2😀')).toBe('😀😀');
  });

  it('en küçük geçerli sayı 1 kabul edilir: "1a" -> "a"', () => {
    expect(decode('1a')).toBe('a');
  });

  it('çok basamaklı sayı onluk olarak okunur: "10a" -> on tane "a"', () => {
    expect(decode('10a')).toBe('aaaaaaaaaa');
  });

  it('sayısız karakter RangeError fırlatır: "a"', () => {
    expect(() => decode('a')).toThrow(RangeError);
  });

  it('sayısız karakter RangeError fırlatır: "2ab"', () => {
    expect(() => decode('2ab')).toThrow(RangeError);
  });

  it('sonda karaktersiz sayı RangeError fırlatır: "3a1"', () => {
    expect(() => decode('3a1')).toThrow(RangeError);
  });

  it('sayı 0 olduğunda RangeError fırlatır: "0a"', () => {
    expect(() => decode('0a')).toThrow(RangeError);
  });

  it('baştaki sıfırlı sayı RangeError fırlatır: "03a"', () => {
    expect(() => decode('03a')).toThrow(RangeError);
  });
});

describe('encode ve decode birlikte', () => {
  it('her geçerli girdi için decode(encode(s)) özgün s değerine eşittir', () => {
    const samples = ['', 'a', 'aaabcc', 'abc', '😀😀a', 'ééé', 'zzzzzzzzzzzzzz'];
    for (const s of samples) {
      expect(decode(encode(s))).toBe(s);
    }
  });
});
