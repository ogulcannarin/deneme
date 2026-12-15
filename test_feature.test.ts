import { describe, it, expect } from 'vitest';
import { parseHex, toHex } from './hex_color';

describe('parseHex', () => {
  it('#rrggbb biçimini r, g, b bileşenlerine çevirir: #ff00aa -> {r:255, g:0, b:170}', () => {
    expect(parseHex('#ff00aa')).toEqual({ r: 255, g: 0, b: 170 });
  });

  it('#rgb biçimindeki her haneyi ikiler: #f0a, #ff00aa ile aynı sonucu verir', () => {
    expect(parseHex('#f0a')).toEqual(parseHex('#ff00aa'));
    expect(parseHex('#f0a')).toEqual({ r: 255, g: 0, b: 170 });
  });

  it('#000 ve #fff sınır değerlerini sırasıyla {0,0,0} ve {255,255,255} olarak okur', () => {
    expect(parseHex('#000')).toEqual({ r: 0, g: 0, b: 0 });
    expect(parseHex('#fff')).toEqual({ r: 255, g: 255, b: 255 });
  });

  it('büyük/küçük harf fark etmez: #FFF, #fff ve #Fff aynı sonucu verir', () => {
    expect(parseHex('#FFF')).toEqual({ r: 255, g: 255, b: 255 });
    expect(parseHex('#fff')).toEqual({ r: 255, g: 255, b: 255 });
    expect(parseHex('#Fff')).toEqual({ r: 255, g: 255, b: 255 });
  });

  it('karışık büyük/küçük harfli #rrggbb değerini doğru okur: #AbCdEf -> {171, 205, 239}', () => {
    expect(parseHex('#AbCdEf')).toEqual({ r: 171, g: 205, b: 239 });
  });

  it('# işareti olmayan metni RangeError ile reddeder', () => {
    expect(() => parseHex('ff00aa')).toThrow(RangeError);
  });

  it('5 haneli veya 8 haneli değeri RangeError ile reddeder', () => {
    expect(() => parseHex('#ff00a')).toThrow(RangeError);
    expect(() => parseHex('#ff00aabb')).toThrow(RangeError);
  });

  it('hex olmayan karakter içeren metni RangeError ile reddeder', () => {
    expect(() => parseHex('#ggg')).toThrow(RangeError);
    expect(() => parseHex('#ff00zz')).toThrow(RangeError);
  });

  it('boş metni ve yalnızca # işaretini RangeError ile reddeder', () => {
    expect(() => parseHex('')).toThrow(RangeError);
    expect(() => parseHex('#')).toThrow(RangeError);
  });

  it('sondaki boşluk içeren metni RangeError ile reddeder', () => {
    expect(() => parseHex('#ff00aa ')).toThrow(RangeError);
  });
});

describe('toHex', () => {
  it('bileşenleri #rrggbb biçiminde, küçük harfle döndürür: {171, 205, 239} -> #abcdef', () => {
    expect(toHex({ r: 171, g: 205, b: 239 })).toBe('#abcdef');
  });

  it('her bileşeni iki haneye tamamlar: {r:1, g:2, b:3} -> #010203', () => {
    expect(toHex({ r: 1, g: 2, b: 3 })).toBe('#010203');
  });

  it('0 ve 255 sınır değerlerini kabul eder: {0,0,0} -> #000000, {255,255,255} -> #ffffff', () => {
    expect(toHex({ r: 0, g: 0, b: 0 })).toBe('#000000');
    expect(toHex({ r: 255, g: 255, b: 255 })).toBe('#ffffff');
  });

  it('255 üstü bir bileşeni RangeError ile reddeder', () => {
    expect(() => toHex({ r: 256, g: 0, b: 0 })).toThrow(RangeError);
    expect(() => toHex({ r: 0, g: 256, b: 0 })).toThrow(RangeError);
    expect(() => toHex({ r: 0, g: 0, b: 256 })).toThrow(RangeError);
  });

  it('0 altındaki bir bileşeni RangeError ile reddeder', () => {
    expect(() => toHex({ r: -1, g: 0, b: 0 })).toThrow(RangeError);
    expect(() => toHex({ r: 0, g: -1, b: 0 })).toThrow(RangeError);
    expect(() => toHex({ r: 0, g: 0, b: -1 })).toThrow(RangeError);
  });

  it('tam sayı olmayan bir bileşeni (1.5) RangeError ile reddeder', () => {
    expect(() => toHex({ r: 1.5, g: 0, b: 0 })).toThrow(RangeError);
  });

  it('sayı olmayan bir bileşeni (NaN) RangeError ile reddeder', () => {
    expect(() => toHex({ r: NaN, g: 0, b: 0 })).toThrow(RangeError);
  });
});

describe('parseHex ve toHex birlikte', () => {
  it('parseHex sonucunu toHex ile geri çevirmek #rgb değerini #rrggbb olarak verir: #f0a -> #ff00aa', () => {
    expect(toHex(parseHex('#f0a'))).toBe('#ff00aa');
  });
});
