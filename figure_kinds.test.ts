import { describe, it, expect } from 'vitest';
import { Shape, Circle, Rect, Square } from './figure_kinds';
import { ShapeRegistry } from './figure_store';

describe('Circle', () => {
  it('Circle alanı pi*r^2 ve çevresi 2*pi*r döndürür', () => {
    const c = new Circle('c', 2);
    expect(c.area()).toBeCloseTo(Math.PI * 4, 10);
    expect(c.perimeter()).toBeCloseTo(2 * Math.PI * 2, 10);
  });
  it('Circle adını name üyesinde saklar', () => {
    expect(new Circle('daire', 1).name).toBe('daire');
  });
  it('Circle yarıçapı 0 iken RangeError fırlatır', () => {
    expect(() => new Circle('c', 0)).toThrow(RangeError);
  });
  it('Circle negatif yarıçapta RangeError fırlatır', () => {
    expect(() => new Circle('c', -1)).toThrow(RangeError);
  });
  it('Circle boş adla RangeError fırlatır', () => {
    expect(() => new Circle('', 1)).toThrow(RangeError);
  });
  it('Circle en küçük pozitif yarıçapı 0.001 kabul eder', () => {
    expect(new Circle('c', 0.001).area()).toBeCloseTo(Math.PI * 0.000001, 12);
  });
});

describe('Rect', () => {
  it('Rect alanı genişlik*yükseklik ve çevresi 2*(genişlik+yükseklik) döndürür', () => {
    const r = new Rect('r', 2, 3);
    expect(r.area()).toBe(6);
    expect(r.perimeter()).toBe(10);
  });
  it('Rect adını name üyesinde saklar', () => {
    expect(new Rect('dikdortgen', 2, 3).name).toBe('dikdortgen');
  });
  it('Rect genişlik 0 veya negatifken RangeError fırlatır', () => {
    expect(() => new Rect('r', 0, 3)).toThrow(RangeError);
    expect(() => new Rect('r', -2, 3)).toThrow(RangeError);
  });
  it('Rect yükseklik 0 veya negatifken RangeError fırlatır', () => {
    expect(() => new Rect('r', 2, 0)).toThrow(RangeError);
    expect(() => new Rect('r', 2, -3)).toThrow(RangeError);
  });
  it('Rect boş adla RangeError fırlatır', () => {
    expect(() => new Rect('', 2, 3)).toThrow(RangeError);
  });
  it('Yalnızca boşluktan oluşan ad geçerlidir ve hata fırlatmaz', () => {
    expect(new Rect(' ', 1, 1).name).toBe(' ');
    expect(new Circle('  ', 1).name).toBe('  ');
  });
});

describe('ShapeRegistry', () => {
  it('Circle ve Rect Shape türü olarak kayıt defterine eklenebilir', () => {
    const shapes: Shape[] = [new Circle('c', 1), new Rect('r', 2, 3)];
    const reg = new ShapeRegistry();
    for (const s of shapes) reg.add(s);
    expect(reg.totalArea()).toBeCloseTo(Math.PI + 6, 10);
  });
  it('Boş kayıt defterinde totalArea 0 döndürür', () => {
    expect(new ShapeRegistry().totalArea()).toBe(0);
  });
  it('Eklenen şeklin alanı totalArea değerine yansır', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('r', 2, 3));
    expect(reg.totalArea()).toBe(6);
  });
  it('totalArea tüm kayıtlı şekillerin alanlarının toplamını döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 2));
    reg.add(new Circle('c', 1));
    expect(reg.totalArea()).toBeCloseTo(2 + Math.PI, 10);
  });
  it('Aynı adlı ikinci şekil eklenirse RangeError fırlatır', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 1));
    expect(() => reg.add(new Rect('a', 2, 2))).toThrow(RangeError);
  });
  it('Hata veren add çağrısı mevcut kayıtları değiştirmez', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 1));
    expect(() => reg.add(new Rect('a', 2, 2))).toThrow(RangeError);
    expect(reg.totalArea()).toBe(1);
  });
  it('Ad eşleşmesi büyük küçük harfe duyarlıdır A ve a ayrı şekillerdir', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('A', 1, 1));
    reg.add(new Rect('a', 2, 2));
    expect(reg.totalArea()).toBe(5);
  });
  it('Boş kayıt defterinde largest undefined döndürür', () => {
    expect(new ShapeRegistry().largest()).toBeUndefined();
  });
  it('largest en büyük alanlı şekli döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('small', 1, 1));
    reg.add(new Rect('big', 3, 3));
    reg.add(new Circle('mid', 1));
    expect(reg.largest()?.name).toBe('big');
  });
  it('largest eşit alanda önce eklenen şekli döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('first', 2, 2));
    reg.add(new Rect('second', 1, 4));
    expect(reg.largest()?.name).toBe('first');
  });
  it('remove var olan adı kaldırır ve true döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 2));
    expect(reg.remove('a')).toBe(true);
    expect(reg.totalArea()).toBe(0);
  });
  it('remove olmayan ad için false döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 2));
    expect(reg.remove('yok')).toBe(false);
    expect(reg.totalArea()).toBe(2);
  });
  it('remove ad eşleşmesinde büyük küçük harfe duyarlıdır', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('A', 1, 2));
    expect(reg.remove('a')).toBe(false);
    expect(reg.totalArea()).toBe(2);
  });
  it('Kaldırılan adla yeni şekil eklenebilir', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 2));
    reg.remove('a');
    reg.add(new Rect('a', 2, 2));
    expect(reg.totalArea()).toBe(4);
  });
  it('remove sonrası totalArea kaldırılan şeklin alanını çıkarır', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 2));
    reg.add(new Circle('b', 1));
    reg.remove('a');
    expect(reg.totalArea()).toBeCloseTo(Math.PI, 10);
  });
});

describe('Square', () => {
  it('Square alanı kenar*kenar ve çevresi 4*kenar döndürür', () => {
    const s = new Square('s', 3);
    expect(s.area()).toBe(9);
    expect(s.perimeter()).toBe(12);
  });
  it('Square adını name üyesinde saklar', () => {
    expect(new Square('kare', 2).name).toBe('kare');
  });
  it('Square kenarı 0 iken RangeError fırlatır', () => {
    expect(() => new Square('s', 0)).toThrow(RangeError);
  });
  it('Square negatif kenarda RangeError fırlatır', () => {
    expect(() => new Square('s', -1)).toThrow(RangeError);
  });
  it('Square boş adla RangeError fırlatır', () => {
    expect(() => new Square('', 1)).toThrow(RangeError);
  });
  it('Square en küçük pozitif kenar 0.001 kabul eder', () => {
    expect(new Square('s', 0.001).area()).toBeCloseTo(0.000001, 12);
  });
  it('Square Shape türü olarak ShapeRegistry e eklenebilir', () => {
    const shape: Shape = new Square('s', 2);
    const reg = new ShapeRegistry();
    reg.add(shape);
    expect(reg.totalArea()).toBe(4);
  });
});

describe('ShapeRegistry.byPerimeter', () => {
  it('byPerimeter kayıtlı şekilleri çevreye göre artan sırada adlarıyla döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('uzun', 5, 1));
    reg.add(new Circle('d', 1));
    reg.add(new Square('k', 2));
    expect(reg.byPerimeter()).toEqual(['d', 'k', 'uzun']);
  });
  it('byPerimeter eşit çevrede şekilleri ekleniş sırasıyla döndürür', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('a', 1, 3));
    reg.add(new Rect('b', 2, 2));
    reg.add(new Rect('c', 1, 1));
    reg.add(new Square('s', 2));
    expect(reg.byPerimeter()).toEqual(['c', 'a', 'b', 's']);
  });
  it('byPerimeter kaldırılan şekli listeye koymaz', () => {
    const reg = new ShapeRegistry();
    reg.add(new Rect('x', 1, 2));
    reg.add(new Rect('y', 1, 1));
    reg.remove('y');
    expect(reg.byPerimeter()).toEqual(['x']);
  });
});
