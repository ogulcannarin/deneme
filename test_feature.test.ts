import { describe, it, expect } from 'vitest';
import { parseHex, toHex } from './hex_color';

describe('parseHex', () => {
  it('#rrggbb biçimini r, g, b bileşenlerine ayırır: #1a2B3c -> r=26, g=43, b=60', () => {
    expect(parseHex('#1a2B3c')).toEqual({ r: 26, g: 43, b: 60 });
  });

  it('#rgb biçimindeki her haneyi ikiler: #f0a -> r=255, g=0, b=170', () => {
    expect(parseHex('#f0a')).toEqual({ r: 255, g: 0, b: 170 });
  });

  it('Onaltılık hane büyük/küçük harf duyarsızdır: #F0A ile #f0a aynı sonucu verir', () => {
    expect(parseHex('#F0A')).toEqual(parseHex('#f0a'));
    expect(parseHex('#F0A')).toEqual({ r: 255, g: 0, b: 170 });
  });

  it('Sınır değerler: #000 -> r=0, g=0, b=0 ve #fff -> r=255, g=255, b=255', () => {
    expect(parseHex('#000')).toEqual({ r: 0, g: 0, b: 0 });
    expect(parseHex('#fff')).toEqual({ r: 255, g: 255, b: 255 });
  });

  it('#rrggbb sınır değerleri: #000000 -> 0,0,0 ve #FFFFFF -> 255,255,255', () => {
    expect(parseHex('#000000')).toEqual({ r: 0, g: 0, b: 0 });
    expect(parseHex('#FFFFFF')).toEqual({ r: 255, g: 255, b: 255 });
  });

  it('Önek olmayan metin (#siz: fff) RangeError fırlatır', () => {
    expect(() => parseHex('fff')).toThrow(RangeError);
  });

  it('4 haneli metin (#ffff) RangeError fırlatır', () => {
    expect(() => parseHex('#ffff')).toThrow(RangeError);
  });

  it('8 haneli metin (#ffffffff) RangeError fırlatır', () => {
    expect(() => parseHex('#ffffffff')).toThrow(RangeError);
  });

  it('Onaltılık olmayan karakter içeren metin (#gggggg) RangeError fırlatır', () => {
    expect(() => parseHex('#gggggg')).toThrow(RangeError);
  });

  it('Baştaki/sondaki boşluk içeren metin (" #fff ") geçerli biçim değildir ve RangeError fırlatır', () => {
    expect(() => parseHex(' #fff ')).toThrow(RangeError);
  });
});

describe('toHex', () => {
  it('Bileşenleri küçük harfli #rrggbb metnine çevirir: {255,0,170} -> "#ff00aa"', () => {
    expect(toHex({ r: 255, g: 0, b: 170 })).toBe('#ff00aa');
  });

  it('Çıktı küçük harflidir: {171,205,239} -> "#abcdef"', () => {
    expect(toHex({ r: 171, g: 205, b: 239 })).toBe('#abcdef');
  });

  it('Sınır değerler 0 ve 255 kabul edilir: {0,0,0} -> "#000000" ve {255,255,255} -> "#ffffff"', () => {
    expect(toHex({ r: 0, g: 0, b: 0 })).toBe('#000000');
    expect(toHex({ r: 255, g: 255, b: 255 })).toBe('#ffffff');
  });

  it('Bileşen 256 ise RangeError fırlatır', () => {
    expect(() => toHex({ r: 256, g: 0, b: 0 })).toThrow(RangeError);
  });

  it('Bileşen -1 ise RangeError fırlatır', () => {
    expect(() => toHex({ r: 0, g: -1, b: 0 })).toThrow(RangeError);
  });

  it('Tam sayı olmayan bileşen (1.5) RangeError fırlatır', () => {
    expect(() => toHex({ r: 0, g: 0, b: 1.5 })).toThrow(RangeError);
  });

  it('NaN bileşen RangeError fırlatır', () => {
    expect(() => toHex({ r: NaN, g: 0, b: 0 })).toThrow(RangeError);
  });

  it('Sonsuz bileşen (Infinity) RangeError fırlatır', () => {
    expect(() => toHex({ r: 0, g: Infinity, b: 0 })).toThrow(RangeError);
  });
});

describe('parseHex ve toHex birlikte', () => {
  it('toHex(parseHex("#f0a")) sonucu "#ff00aa" olur', () => {
    expect(toHex(parseHex('#f0a'))).toBe('#ff00aa');
  });
});
