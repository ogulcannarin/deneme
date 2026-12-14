import { describe, it, expect } from 'vitest';
import { Inventory } from './stock_counter';

describe('Inventory.add', () => {
  it('add qty değerlerini sku stoğuna toplar: add("apple",3) ve add("apple",2) sonrasında count("apple") 5 döndürür', () => {
    const inv = new Inventory();
    inv.add('apple', 3);
    inv.add('apple', 2);
    expect(inv.count('apple')).toBe(5);
  });

  it('boş sku ile add çağrısı RangeError fırlatır ve hiçbir sku stoka eklenmez (skus() boş kalır)', () => {
    const inv = new Inventory();
    expect(() => inv.add('', 1)).toThrow(RangeError);
    expect(inv.skus()).toEqual([]);
  });

  it('qty pozitif tam sayı değilse (0, -1, 1.5, NaN, Infinity) add RangeError fırlatır ve stok değişmez', () => {
    const inv = new Inventory();
    inv.add('pear', 2);
    for (const bad of [0, -1, 1.5, NaN, Infinity]) {
      expect(() => inv.add('pear', bad)).toThrow(RangeError);
    }
    expect(inv.count('pear')).toBe(2);
  });

  it('qty tam olarak 1 olduğunda add kabul edilir ve count 1 döndürür (alt sınır)', () => {
    const inv = new Inventory();
    inv.add('x', 1);
    expect(inv.count('x')).toBe(1);
  });
});

describe('Inventory.remove', () => {
  it('remove qty kadar stoktan düşer: add 5 sonra remove 2 ile count 3 olur', () => {
    const inv = new Inventory();
    inv.add('apple', 5);
    inv.remove('apple', 2);
    expect(inv.count('apple')).toBe(3);
  });

  it('qty pozitif tam sayı değilse (0, -1, 1.5, NaN, Infinity) remove RangeError fırlatır ve stok değişmez', () => {
    const inv = new Inventory();
    inv.add('pear', 2);
    for (const bad of [0, -1, 1.5, NaN, Infinity]) {
      expect(() => inv.remove('pear', bad)).toThrow(RangeError);
    }
    expect(inv.count('pear')).toBe(2);
  });

  it('stoktan fazla qty çıkarılmaya çalışılırsa remove Error fırlatır ve stok değişmez', () => {
    const inv = new Inventory();
    inv.add('apple', 2);
    expect(() => inv.remove('apple', 3)).toThrow(Error);
    expect(inv.count('apple')).toBe(2);
  });

  it('bilinmeyen sku için remove Error fırlatır (stok 0 kabul edilir)', () => {
    const inv = new Inventory();
    expect(() => inv.remove('ghost', 1)).toThrow(Error);
    expect(inv.count('ghost')).toBe(0);
  });

  it('mevcut stok tam olarak qty kadarsa remove kabul edilir ve count 0 döndürür (sınır değer)', () => {
    const inv = new Inventory();
    inv.add('apple', 3);
    inv.remove('apple', 3);
    expect(inv.count('apple')).toBe(0);
  });
});

describe('Inventory.count', () => {
  it('bilinmeyen sku için count 0 döndürür', () => {
    const inv = new Inventory();
    expect(inv.count('unknown')).toBe(0);
  });
});

describe('Inventory.skus', () => {
  it('yeni oluşturulmuş envanterde skus boş dizi döndürür', () => {
    const inv = new Inventory();
    expect(inv.skus()).toEqual([]);
  });

  it('skus yalnızca stoğu 0dan büyük olan sku leri alfabetik sırayla döndürür', () => {
    const inv = new Inventory();
    inv.add('banana', 1);
    inv.add('apple', 2);
    inv.add('cherry', 1);
    inv.remove('cherry', 1);
    expect(inv.skus()).toEqual(['apple', 'banana']);
  });
});

describe('hata durumlarında stok değişmez', () => {
  it('başarısız remove çağrısından sonra count ve skus önceki değerlerini korur', () => {
    const inv = new Inventory();
    inv.add('apple', 2);
    inv.add('banana', 1);
    expect(() => inv.remove('apple', 5)).toThrow(Error);
    expect(inv.count('apple')).toBe(2);
    expect(inv.skus()).toEqual(['apple', 'banana']);
  });
});
