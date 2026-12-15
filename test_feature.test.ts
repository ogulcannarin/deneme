import { describe, it, expect } from 'vitest';
import { encode, decode } from './run_length';

describe('encode', () => {
  it('encode("aaabcc") "3a1b2c" döndürür: ardışık aynı karakterler uzunluk + karakter olarak yazılır', () => {
    expect(encode('aaabcc')).toBe('3a1b2c');
  });

  it('encode("abc") "1a1b1c" döndürür: tek karakterlik her koşu da 1 ile yazılır', () => {
    expect(encode('abc')).toBe('1a1b1c');
  });

  it('encode("") boş dize döndürür', () => {
    expect(encode('')).toBe('');
  });

  it('9 tane a için "9a", 10 tane a için "10a" döndürür: koşu uzunluğu tam ondalık sayı olarak yazılır', () => {
    expect(encode('aaaaaaaaa')).toBe('9a');
    expect(encode('aaaaaaaaaa')).toBe('10a');
  });

  it('encode("😀😀") "2😀" döndürür: karakter bir Unicode kod noktasıdır', () => {
    expect(encode('😀😀')).toBe('2😀');
  });

  it('girdide rakam varsa RangeError fırlatır: "a1", "0" ve "9" için', () => {
    expect(() => encode('a1')).toThrow(RangeError);
    expect(() => encode('0')).toThrow(RangeError);
    expect(() => encode('9')).toThrow(RangeError);
  });
});

describe('decode', () => {
  it('decode("3a1b2c") "aaabcc" döndürür: her sayı+karakter çifti o kadar kopyaya açılır', () => {
    expect(decode('3a1b2c')).toBe('aaabcc');
  });

  it('decode("") boş dize döndürür', () => {
    expect(decode('')).toBe('');
  });

  it('decode("1a") "a", decode("10a") on tane a döndürür', () => {
    expect(decode('1a')).toBe('a');
    expect(decode('10a')).toBe('aaaaaaaaaa');
  });

  it('decode("2😀") "😀😀" döndürür: sayıdan sonraki tek Unicode kod noktası kopyalanır', () => {
    expect(decode('2😀')).toBe('😀😀');
  });

  it('sayısı olmayan karakter varsa ("abc") RangeError fırlatır', () => {
    expect(() => decode('abc')).toThrow(RangeError);
  });

  it('sonda karakteri olmayan sayı varsa ("3a2") RangeError fırlatır', () => {
    expect(() => decode('3a2')).toThrow(RangeError);
  });

  it('sayı 0 ise ("0a") RangeError fırlatır', () => {
    expect(() => decode('0a')).toThrow(RangeError);
  });

  it('sayıda baştaki sıfır varsa ("01a") RangeError fırlatır', () => {
    expect(() => decode('01a')).toThrow(RangeError);
  });
});

describe('gidiş-dönüş', () => {
  it('geçerli her girdi s için decode(encode(s)) === s sağlanır', () => {
    const samples = ['', 'a', 'aaabcc', 'abc', 'aaaaaaaaaaaaa', '😀😀', 'x😀😀y', 'ééé'];
    for (const s of samples) {
      expect(decode(encode(s))).toBe(s);
    }
  });
});
