import { describe, it, expect } from 'vitest';
import { Circle, Rect } from './shape_kinds';
import { ShapeRegistry } from './shape_registry';

describe('Şekil türleri', () => {
  it('Circle.area() yarıçap 2 için 4π döndürür', () => {
    expect(new Circle('c', 2).area()).toBeCloseTo(4 * Math.PI, 10);
  });

  it('Circle.perimeter() yarıçap 3 için 6π döndürür', () => {
    expect(new Circle('c', 3).perimeter()).toBeCloseTo(6 * Math.PI, 10);
  });

  it('Rect.area() genişlik 3, yükseklik 4 için 12 döndürür', () => {
    expect(new Rect('r', 3, 4).area()).toBe(12);
  });

  it('Rect.perimeter() genişlik 3, yükseklik 4 için 14 döndürür', () => {
    expect(new Rect('r', 3, 4).perimeter()).toBe(14);
  });

  it('Circle yarıçapı 0 iken RangeError fırlatır', () => {
    expect(() => new Circle('c', 0)).toThrow(RangeError);
  });

  it('Circle yarıçapı negatifken RangeError fırlatır', () => {
    expect(() => new Circle('c', -1)).toThrow(RangeError);
  });

  it('Circle yarıçapı 0.001 (sıfırın hemen üstü) kabul edilir ve alanı π * 0.001² değerindedir', () => {
    const c = new Circle('c', 0.001);
    expect(c.area()).toBeCloseTo(Math.PI * 0.001 * 0.001, 15);
  });

  it('Rect genişliği 0 iken RangeError fırlatır', () => {
    expect(() => new Rect('r', 0, 4)).toThrow(RangeError);
  });

  it('Rect yüksekliği 0 iken RangeError fırlatır', () => {
    expect(() => new Rect('r', 3, 0)).toThrow(RangeError);
  });

  it('Rect genişliği negatifken RangeError fırlatır', () => {
    expect(() => new Rect('r', -3, 4)).toThrow(RangeError);
  });

  it('Rect yüksekliği negatifken RangeError fırlatır', () => {
    expect(() => new Rect('r', 3, -4)).toThrow(RangeError);
  });

  it('Boş ad ile Circle veya Rect oluşturulursa RangeError fırlatır', () => {
    expect(() => new Circle('', 1)).toThrow(RangeError);
    expect(() => new Rect('', 1, 1)).toThrow(RangeError);
  });

  it('Oluşturulan şeklin name özelliği verilen adı taşır', () => {
    expect(new Circle('daire', 1).name).toBe('daire');
    expect(new Rect('dikdörtgen', 1, 2).name).toBe('dikdörtgen');
  });
});

describe('ShapeRegistry', () => {
  it('add şekli kaydeder ve undefined döndürür', () => {
    const reg = new ShapeRegistry();
    const r = new Rect('a', 2, 3);
    expect(reg.add(r)).toBeUndefined();
    expect(reg.totalArea()).toBe(6);
  });

  it('totalArea kayıtlı şekillerin alanlarının toplamını döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Circle('c', 1));
    reg.add(new Rect('r', 2, 3));
    expect(reg.totalArea()).toBeCloseTo(Math.PI + 6, 10);
  });

  it('Kayıt boşken totalArea 0 döndürür', () => {
    expect(new ShapeRegistry().totalArea()).toBe(0);
  });

  it('Aynı adla ikinci şekil eklenirse RangeError fırlatır', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 2, 3));
    expect(() => reg.add(new Circle('a', 1))).toThrow(RangeError);
  });

  it('Kayıt boşken largest undefined döndürür', () => {
    expect(new ShapeRegistry().largest()).toBeUndefined();
  });

  it('largest en büyük alanlı şekli döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('kucuk', 1, 2));
    reg.add(new Rect('buyuk', 5, 4));
    reg.add(new Circle('orta', 1));
    expect(reg.largest()?.name).toBe('buyuk');
  });

  it('Alanları eşit en büyük şekiller arasında largest önce eklenen şekli döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 2, 3));
    reg.add(new Rect('b', 3, 2));
    expect(reg.largest()?.name).toBe('a');
  });

  it('remove var olan adı kaldırır, true döndürür ve totalArea azalır', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 2, 3));
    reg.add(new Rect('b', 1, 1));
    expect(reg.remove('b')).toBe(true);
    expect(reg.totalArea()).toBe(6);
  });

  it('remove yoksa false döndürür ve kayıt değişmez', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 2, 3));
    expect(reg.remove('yok')).toBe(false);
    expect(reg.totalArea()).toBe(6);
    expect(reg.largest()?.name).toBe('a');
  });

  it('Kayıttaki en büyük şekil kaldırılınca largest bir sonraki en büyüğü döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 2, 3));
    reg.add(new Rect('b', 10, 1));
    expect(reg.remove('b')).toBe(true);
    expect(reg.largest()?.name).toBe('a');
  });
});
