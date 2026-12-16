import { describe, it, expect } from 'vitest';
import { encode, decode } from './rle_codec';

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

  it('decode, sayısız karakter olduğunda RangeError fırlatır ("a")', () => {
    expect(() => decode('a')).toThrow(RangeError);
  });

  it('decode, karakterden önce sayısı olmayan bir karakter bulunduğunda RangeError fırlatır ("3ab")', () => {
    expect(() => decode('3ab')).toThrow(RangeError);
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
});
