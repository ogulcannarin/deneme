import { describe, it, expect } from 'vitest';
import { CardError, CoffeeCard } from './coffee_card';

describe('satın alma ve puan', () => {
  it('örnek: 0. gün 20000 alışveriş 20 puan verir, aynı gün ardından 1000 alışveriş 2 puan verir', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 20000)).toBe(20);
    expect(c.purchase(0, 1000)).toBe(2);
  });
  it('999 kuruşluk alışveriş puan vermez', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 999)).toBe(0);
    expect(c.points(0)).toBe(0);
  });
  it('1000 ve 1999 kuruş bronzda 1 puan verir', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 1000)).toBe(1);
    expect(c.purchase(1, 1999)).toBe(1);
  });
  it('purchase 1 kuruşluk tutar geçerlidir ve 0 puan verir', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 1)).toBe(0);
    expect(c.points(0)).toBe(0);
  });
  it('toplam 19999 iken seviye bronz kalır, 1000 kuruş yine 1 puan verir ve sonra gümüş olur', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 19999)).toBe(19);
    expect(c.level(0)).toBe('bronz');
    expect(c.purchase(0, 1000)).toBe(1);
    expect(c.level(0)).toBe('gumus');
  });
  it('toplam 49999 iken seviye gümüş, sonraki 1000 kuruş 2 puan verir ve toplam 50000 üstü altın olur', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 49999)).toBe(49);
    expect(c.level(0)).toBe('gumus');
    expect(c.purchase(0, 1000)).toBe(2);
    expect(c.level(0)).toBe('altin');
  });
  it('önceki seviye altın iken 1000 kuruş 3 puan verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 50000);
    expect(c.level(0)).toBe('altin');
    expect(c.purchase(0, 1000)).toBe(3);
  });
  it('pencere gün-29 dahildir: 29 gün sonra hâlâ gümüş, 30 gün sonra bronz', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(c.level(29)).toBe('gumus');
    expect(c.level(30)).toBe('bronz');
  });
  it('30 gün sonraki alışverişte eski alışveriş pencere dışındadır ve 1 puan verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(c.purchase(30, 1000)).toBe(1);
  });
  it('29 gün sonraki alışverişte eski alışveriş pencere içindedir ve 2 puan verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(c.purchase(29, 1000)).toBe(2);
  });
  it('purchase seviyesi bu alışveriş eklenmeden önceki seviyedir', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 20000)).toBe(20);
    expect(c.level(0)).toBe('gumus');
  });
  it('harcama yapılması seviyeyi değiştirmez', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(c.redeem(0, 20)).toBe(1000);
    expect(c.level(0)).toBe('gumus');
  });
});

describe('geçerlilik süresi ve puan sorgusu', () => {
  it('d gününde kazanılan puan d+89 gününde geçerlidir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 1000);
    expect(c.points(89)).toBe(1);
  });
  it('d gününde kazanılan puan d+90 gününde silinir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 1000);
    expect(c.points(90)).toBe(0);
  });
  it('points farklı günlerde kazanılan puanları süreleriyle toplar', () => {
    const c = new CoffeeCard();
    c.purchase(0, 1000);
    c.purchase(50, 1000);
    expect(c.points(50)).toBe(2);
    expect(c.points(90)).toBe(1);
  });
  it('boş kartta level bronz ve points sıfırdır', () => {
    const c = new CoffeeCard();
    expect(c.level(0)).toBe('bronz');
    expect(c.points(0)).toBe(0);
  });
});

describe('harcama', () => {
  it('redeem puan başına 50 kuruş indirim verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(c.redeem(0, 20)).toBe(1000);
    expect(c.points(0)).toBe(0);
  });
  it('redeem 30 puan için 1500 kuruş döner', () => {
    const c = new CoffeeCard();
    expect(c.purchase(0, 30000)).toBe(30);
    expect(c.redeem(0, 30)).toBe(1500);
    expect(c.points(0)).toBe(0);
  });
  it('redeem en eski kazanılan puanları önce harcar', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    c.purchase(60, 20000);
    expect(c.points(60)).toBe(40);
    expect(c.redeem(60, 20)).toBe(1000);
    expect(c.points(90)).toBe(20);
  });
  it('redeem kısmi bir partiden doğru harcar', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    c.purchase(60, 20000);
    expect(c.redeem(60, 25)).toBe(1250);
    expect(c.points(90)).toBe(15);
  });
  it('redeem süresi dolmuş puanları saymaz', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    c.purchase(60, 20000);
    expect(() => c.redeem(90, 21)).toThrow(CardError);
    expect(c.redeem(90, 20)).toBe(1000);
  });
  it('redeem 20 puandan az istenirse CardError verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(() => c.redeem(0, 19)).toThrow(CardError);
    expect(c.points(0)).toBe(20);
  });
  it('redeem geçerli puandan fazlasını istenirse CardError verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(() => c.redeem(0, 21)).toThrow(CardError);
    expect(c.points(0)).toBe(20);
  });
  it('redeem tam sayı olmayan puan ile CardError verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(() => c.redeem(0, 20.5)).toThrow(CardError);
  });
  it('redeem negatif puan ile CardError verir', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(() => c.redeem(0, -20)).toThrow(CardError);
  });
});

describe('girdi doğrulama', () => {
  it('purchase sıfır tutarla CardError verir', () => {
    const c = new CoffeeCard();
    expect(() => c.purchase(0, 0)).toThrow(CardError);
  });
  it('purchase negatif tutarla CardError verir', () => {
    const c = new CoffeeCard();
    expect(() => c.purchase(0, -1000)).toThrow(CardError);
  });
  it('purchase tam sayı olmayan tutarla CardError verir', () => {
    const c = new CoffeeCard();
    expect(() => c.purchase(0, 1000.5)).toThrow(CardError);
  });
  it('başarısız purchase kartı değiştirmez', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(() => c.purchase(0, 0)).toThrow(CardError);
    expect(c.points(0)).toBe(20);
    expect(c.level(0)).toBe('gumus');
  });
  it('başarısız redeem puanları değiştirmez', () => {
    const c = new CoffeeCard();
    c.purchase(0, 20000);
    expect(() => c.redeem(0, 21)).toThrow(CardError);
    expect(c.redeem(0, 20)).toBe(1000);
  });
});

describe('gün sırası', () => {
  it('purchase geri giden günle CardError verir', () => {
    const c = new CoffeeCard();
    c.purchase(5, 1000);
    expect(() => c.purchase(4, 1000)).toThrow(CardError);
  });
  it('aynı güne yapılan çağrılara izin verilir', () => {
    const c = new CoffeeCard();
    expect(c.purchase(5, 1000)).toBe(1);
    expect(c.purchase(5, 1000)).toBe(1);
  });
  it('points geri giden günle CardError verir', () => {
    const c = new CoffeeCard();
    c.purchase(5, 1000);
    expect(() => c.points(4)).toThrow(CardError);
  });
  it('level geri giden günle CardError verir', () => {
    const c = new CoffeeCard();
    c.purchase(5, 1000);
    expect(() => c.level(4)).toThrow(CardError);
  });
  it('redeem geri giden günle CardError verir ve puanları değiştirmez', () => {
    const c = new CoffeeCard();
    c.purchase(5, 20000);
    expect(() => c.redeem(4, 20)).toThrow(CardError);
    expect(c.points(5)).toBe(20);
  });
  it('hata veren çağrı güne sayılmaz: 7. günde hatalı çağrıdan sonra 6. gün kabul edilir', () => {
    const c = new CoffeeCard();
    expect(c.purchase(5, 1000)).toBe(1);
    expect(() => c.purchase(7, 0)).toThrow(CardError);
    expect(c.purchase(6, 1000)).toBe(1);
  });
  it('başarılı okuma çağrısı günü ilerletir, sonraki geri gün CardError verir', () => {
    const c = new CoffeeCard();
    expect(c.points(10)).toBe(0);
    expect(() => c.purchase(5, 1000)).toThrow(CardError);
  });
});
