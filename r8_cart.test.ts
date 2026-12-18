import { describe, it, expect } from 'vitest';
import { cartTotal, UnknownCodeError } from './r8_cart';

describe('cartTotal', () => {
  it('toplam her kalemin price*qty toplamıdır', () => {
    expect(cartTotal([{ price: 100, qty: 2 }, { price: 50, qty: 3 }])).toBe(350);
  });

  it('boş sepetin toplamı 0 dır', () => {
    expect(cartTotal([])).toBe(0);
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

  it('qty 1 (pozitif tam sayının en küçüğü) kabul edilir ve toplam price olur', () => {
    expect(cartTotal([{ price: 100, qty: 1 }])).toBe(100);
  });

  it('kod verilmezse toplam aynen döner', () => {
    expect(cartTotal([{ price: 100, qty: 2 }, { price: 50, qty: 3 }])).toBe(350);
  });

  it('kod undefined ise toplam aynen döner', () => {
    expect(cartTotal([{ price: 1000, qty: 1 }], undefined)).toBe(1000);
  });

  it('YUZDE10 kodu 1000 toplamından 100 düşer ve sonuç 900 olur', () => {
    expect(cartTotal([{ price: 1000, qty: 1 }], 'YUZDE10')).toBe(900);
  });

  it('YUZDE10 kodu 995 toplamından onda birin aşağı yuvarlanmışı olan 99 düşer ve sonuç 896 olur', () => {
    expect(cartTotal([{ price: 995, qty: 1 }], 'YUZDE10')).toBe(896);
  });

  it('YUZDE10 kodu 9 toplamından 0 düşer ve sonuç 9 olur', () => {
    expect(cartTotal([{ price: 9, qty: 1 }], 'YUZDE10')).toBe(9);
  });

  it('SABIT50 kodu 200 toplamından 50 düşer ve sonuç 150 olur', () => {
    expect(cartTotal([{ price: 200, qty: 1 }], 'SABIT50')).toBe(150);
  });

  it('SABIT50 kodu tam 50 toplamda sonucu 0 yapar', () => {
    expect(cartTotal([{ price: 50, qty: 1 }], 'SABIT50')).toBe(0);
  });

  it('SABIT50 kodu 30 toplamda sonucu 0 altına indirmez ve sonuç 0 olur', () => {
    expect(cartTotal([{ price: 30, qty: 1 }], 'SABIT50')).toBe(0);
  });

  it('bilinmeyen kod FOO için UnknownCodeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: 1 }], 'FOO')).toThrow(UnknownCodeError);
  });

  it('küçük harfli yuzde10 bilinmeyen kod sayılır ve UnknownCodeError fırlatılır', () => {
    expect(() => cartTotal([{ price: 100, qty: 1 }], 'yuzde10')).toThrow(UnknownCodeError);
  });

  it('fırlatılan UnknownCodeError bir Error örneğidir', () => {
    let caught: unknown = undefined;
    try {
      cartTotal([{ price: 100, qty: 1 }], 'FOO');
    } catch (e) {
      caught = e;
    }
    expect(caught).toBeInstanceOf(UnknownCodeError);
    expect(caught).toBeInstanceOf(Error);
  });
});
