import { describe, it, expect } from 'vitest';
import { cartTotal, UnknownCodeError } from './r8_cart';

describe('dışa aktarım', () => {
  it('cartTotal ve UnknownCodeError r8_cart modülünden dışa aktarılır ve boş sepet 0 döner', () => {
    expect(cartTotal([])).toBe(0);
    expect(() => cartTotal([], 'X')).toThrow(UnknownCodeError);
  });
});

describe('sepet toplamı', () => {
  it('boş sepetin toplamı 0 dır', () => {
    expect(cartTotal([])).toBe(0);
  });

  it('toplam her kalemin price * qty değerlerinin toplamıdır', () => {
    expect(cartTotal([{ price: 250, qty: 2 }, { price: 100, qty: 3 }])).toBe(800);
  });

  it('qty 1 kabul edilir ve toplam price * 1 olur', () => {
    expect(cartTotal([{ price: 500, qty: 1 }])).toBe(500);
  });

  it('qty 0 ise RangeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: 0 }])).toThrow(RangeError);
  });

  it('qty -1 ise RangeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: -1 }])).toThrow(RangeError);
  });

  it('qty 1.5 ise RangeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: 1.5 }])).toThrow(RangeError);
  });

  it('qty geçersizse bilinmeyen kod olsa bile önce RangeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: 0 }], 'FOO')).toThrow(RangeError);
  });

  it('geçerli kalemlerin yanında bir kalemin qty si 0 ise RangeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: 1 }, { price: 100, qty: 0 }])).toThrow(RangeError);
  });
});

describe('indirim yok', () => {
  it('kod verilmezse toplam aynen döner', () => {
    expect(cartTotal([{ price: 300, qty: 2 }])).toBe(600);
  });

  it('kod undefined verilirse toplam aynen döner', () => {
    expect(cartTotal([{ price: 300, qty: 2 }], undefined)).toBe(600);
  });
});

describe('YUZDE10 kodu', () => {
  it('YUZDE10 toplamın onda birinin aşağı yuvarlanmışını düşer: 995 için 896', () => {
    expect(cartTotal([{ price: 995, qty: 1 }], 'YUZDE10')).toBe(896);
  });

  it('YUZDE10 tam onda bir olan toplamda 1000 için 900 döner', () => {
    expect(cartTotal([{ price: 1000, qty: 1 }], 'YUZDE10')).toBe(900);
  });

  it('YUZDE10 toplam 9 iken indirim uygulamaz ve 9 döner', () => {
    expect(cartTotal([{ price: 9, qty: 1 }], 'YUZDE10')).toBe(9);
  });

  it('YUZDE10 toplam 19 iken 18 döner', () => {
    expect(cartTotal([{ price: 19, qty: 1 }], 'YUZDE10')).toBe(18);
  });

  it('YUZDE10 boş sepette 0 döner', () => {
    expect(cartTotal([], 'YUZDE10')).toBe(0);
  });
});

describe('SABIT50 kodu', () => {
  it('SABIT50 toplamdan 50 düşer: 120 için 70 döner', () => {
    expect(cartTotal([{ price: 120, qty: 1 }], 'SABIT50')).toBe(70);
  });

  it('SABIT50 toplam tam 50 iken sonuç 0 döner', () => {
    expect(cartTotal([{ price: 50, qty: 1 }], 'SABIT50')).toBe(0);
  });

  it('SABIT50 toplam 51 iken sonuç 1 döner', () => {
    expect(cartTotal([{ price: 51, qty: 1 }], 'SABIT50')).toBe(1);
  });

  it('SABIT50 toplam 50 dan küçükken sonuç 0 ın altına inmez ve 0 döner', () => {
    expect(cartTotal([{ price: 30, qty: 1 }], 'SABIT50')).toBe(0);
  });

  it('SABIT50 boş sepette 0 döner', () => {
    expect(cartTotal([], 'SABIT50')).toBe(0);
  });
});

describe('bilinmeyen kod', () => {
  it('bilinmeyen kod FOO için UnknownCodeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: 1 }], 'FOO')).toThrow(UnknownCodeError);
  });

  it('UnknownCodeError sınıfından oluşturulan bir nesne Error örneğidir', () => {
    const err = new UnknownCodeError('bilinmeyen kod');
    expect(err).toBeInstanceOf(Error);
    expect(err).toBeInstanceOf(UnknownCodeError);
  });

  it('küçük harfli yuzde10 kodu UnknownCodeError fırlatır', () => {
    expect(() => cartTotal([{ price: 100, qty: 1 }], 'yuzde10')).toThrow(UnknownCodeError);
  });

  it('boş string kodu UnknownCodeError fırlatır', () => {
    expect(() => cartTotal([{ price: 100, qty: 1 }], '')).toThrow(UnknownCodeError);
  });

  it('geçerli SABIT50 kodu UnknownCodeError fırlatmaz ve 100 toplamdan 50 düşer, sonuç 50 olur', () => {
    expect(cartTotal([{ price: 100, qty: 1 }], 'SABIT50')).toBe(50);
  });
});
