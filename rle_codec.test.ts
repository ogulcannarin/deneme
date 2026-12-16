import { describe, it, expect } from 'vitest';
import { encode, decode, encodeCompact } from './rle_codec';

describe('encode', () => {
  it('encode, "aaabcc" değerini "3a1b2c" yapar', () => {
    expect(encode('aaabcc')).toBe('3a1b2c');
  });

  it('encode, her ardışık tekrar grubunu sayı ve karakterle kodlar; tek karakter için sayı 1 yazılır', () => {
    expect(encode('abc')).toBe('1a1b1c');
  });

  it('encode, 12 tekrarlı \'a\' karakterini "12a" yapar (çok basamaklı sayı)', () => {
    expect(encode('aaaaaaaaaaaa')).toBe('12a');
  });

  it('encode, boşluk karakterlerini de aynı kuralla kodlar: "  " -> "2 "', () => {
    expect(encode('  ')).toBe('2 ');
  });

  it('encode, boş dizeyi boş dizeye çevirir', () => {
    expect(encode('')).toBe('');
  });

  it('encode, girdide rakam varsa RangeError fırlatır ("a1")', () => {
    expect(() => encode('a1')).toThrow(RangeError);
  });

  it('encode, girdide rakam varsa RangeError fırlatır ("0")', () => {
    expect(() => encode('0')).toThrow(RangeError);
  });

  it('encode, girdide rakam varsa RangeError fırlatır ("9x")', () => {
    expect(() => encode('9x')).toThrow(RangeError);
  });
});

describe('encodeCompact', () => {
  it('encodeCompact, "aaabcc" değerini "3ab2c" yapar', () => {
    expect(encodeCompact('aaabcc')).toBe('3ab2c');
  });

  it('encodeCompact, tek karakterler için sayı yazmaz ("abc" -> "abc")', () => {
    expect(encodeCompact('abc')).toBe('abc');
  });

  it('encodeCompact, 12 tekrarlı a karakterini "12a" yapar', () => {
    expect(encodeCompact('aaaaaaaaaaaa')).toBe('12a');
  });

  it('encodeCompact, boş dizeyi boş dizeye çevirir', () => {
    expect(encodeCompact('')).toBe('');
  });

  it('encodeCompact, girdide rakam varsa RangeError fırlatır ("a1")', () => {
    expect(() => encodeCompact('a1')).toThrow(RangeError);
  });

  it('encodeCompact, girdide rakam varsa RangeError fırlatır ("0")', () => {
    expect(() => encodeCompact('0')).toThrow(RangeError);
  });

  it('encodeCompact, ASCII olmayan ondalık rakam da RangeError fırlatır (Arapça ٣)', () => {
    expect(() => encodeCompact('\u0663')).toThrow(RangeError);
  });
});

describe('decode', () => {
  it('decode, "3a1b2c" değerini "aaabcc" yapar', () => {
    expect(decode('3a1b2c')).toBe('aaabcc');
  });

  it('decode, "12a" değerini 12 tane \'a\' yapar', () => {
    expect(decode('12a')).toBe('aaaaaaaaaaaa');
  });

  it('decode, "1a" değerini "a" yapar', () => {
    expect(decode('1a')).toBe('a');
  });

  it('decode, "10a" değerini 10 tane \'a\' yapar', () => {
    expect(decode('10a')).toBe('aaaaaaaaaa');
  });

  it('decode, boş dizeyi boş dizeye çevirir', () => {
    expect(decode('')).toBe('');
  });

  it('decode, sayısız karakteri 1 kez sayar ("a" -> "a")', () => {
    expect(decode('a')).toBe('a');
  });

  it('decode, sayısız karakteri 1 kez sayar ("3ab" -> "aaab")', () => {
    expect(decode('3ab')).toBe('aaab');
  });

  it('decode, sayılı ve sayısız karakterleri karışık çözer ("3ab2c" -> "aaabcc")', () => {
    expect(decode('3ab2c')).toBe('aaabcc');
  });

  it('decode, ASCII olmayan rakam sayı değildir ("\u0663a" -> "\u0663a")', () => {
    expect(decode('\u0663a')).toBe('\u0663a');
  });

  it('decode, sonda karakteri olmayan bir sayı varsa RangeError fırlatır ("3a2")', () => {
    expect(() => decode('3a2')).toThrow(RangeError);
  });

  it('decode, sayı 0 ise RangeError fırlatır ("0a")', () => {
    expect(() => decode('0a')).toThrow(RangeError);
  });

  it('decode, baştaki sıfırı olan sayıda RangeError fırlatır ("01a")', () => {
    expect(() => decode('01a')).toThrow(RangeError);
  });

  it('decode, baştaki sıfırı olan sayıda RangeError fırlatır ("00a")', () => {
    expect(() => decode('00a')).toThrow(RangeError);
  });
});

describe('round trip', () => {
  it('decode(encode(s)) her geçerli girdi için s\'ye eşittir ("aaabcc")', () => {
    expect(decode(encode('aaabcc'))).toBe('aaabcc');
  });

  it('decode(encode(s)) her geçerli girdi için s\'ye eşittir (boş dize)', () => {
    expect(decode(encode(''))).toBe('');
  });

  it('decode(encode(s)) her geçerli girdi için s\'ye eşittir (9 ve 10 tekrarlı karakterler)', () => {
    const s = 'a'.repeat(9) + 'b'.repeat(10) + 'c';
    expect(decode(encode(s))).toBe(s);
  });

  it('decode(encode(s)) her geçerli girdi için s\'ye eşittir (karışık metin)', () => {
    const s = 'xx  yyy z';
    expect(decode(encode(s))).toBe(s);
  });

  it('decode(encode(s)) "abc" için de s\'ye eşittir', () => {
    expect(decode(encode('abc'))).toBe('abc');
  });

  it('decode(encodeCompact(s)) her geçerli girdi için s\'ye eşittir ("aaabcc")', () => {
    expect(decode(encodeCompact('aaabcc'))).toBe('aaabcc');
  });

  it('decode(encodeCompact(s)) her geçerli girdi için s\'ye eşittir ("abc")', () => {
    expect(decode(encodeCompact('abc'))).toBe('abc');
  });
});
