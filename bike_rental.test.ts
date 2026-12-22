import { describe, it, expect } from 'vitest';
import { RentalError, BikeRental } from './bike_rental';

function one(): BikeRental {
  return new BikeRental({ A: { capacity: 3, bikes: ['b2', 'b1'] }, B: { capacity: 2, bikes: ['c1'] } });
}

function rideFee(t: number): number {
  const br = new BikeRental({ A: { capacity: 1, bikes: ['x'] } });
  br.rent('u', 'A', 0);
  return br.giveBack('u', 'A', t);
}

describe('kurulum', () => {
  it('kurulumda bir istasyonda kapasiteden fazla bisiklet varsa RentalError fırlatır', () => {
    expect(() => new BikeRental({ A: { capacity: 1, bikes: ['x', 'y'] } })).toThrow(RentalError);
  });

  it('bisiklet sayısı kapasiteye tam eşitse kurulum kabul edilir', () => {
    const br = new BikeRental({ A: { capacity: 2, bikes: ['x', 'y'] } });
    expect(br.bikesAt('A')).toEqual(['x', 'y']);
  });

  it('aynı bisiklet kimliği bir istasyonda iki kez geçiyorsa RentalError fırlatır', () => {
    expect(() => new BikeRental({ A: { capacity: 3, bikes: ['x', 'x'] } })).toThrow(RentalError);
  });

  it('aynı bisiklet kimliği farklı istasyonlarda geçiyorsa RentalError fırlatır', () => {
    expect(() => new BikeRental({ A: { capacity: 2, bikes: ['x'] }, B: { capacity: 2, bikes: ['x'] } })).toThrow(RentalError);
  });
});

describe('kiralama', () => {
  it('rent en küçük alfabetik kimlikli bisikleti verir ve bu kimliği döner', () => {
    expect(one().rent('ali', 'A', 0)).toBe('b1');
  });

  it('rent bisikleti istasyondan çıkarır: bikesAt kalan bisikletleri verir', () => {
    const br = one();
    br.rent('ali', 'A', 0);
    expect(br.bikesAt('A')).toEqual(['b2']);
  });

  it('bikesAt bisiklet kimliklerini alfabetik sırayla döner', () => {
    const br = new BikeRental({ A: { capacity: 3, bikes: ['c', 'a', 'b'] } });
    expect(br.bikesAt('A')).toEqual(['a', 'b', 'c']);
  });

  it('rent tanınmayan istasyonda RentalError fırlatır', () => {
    expect(() => one().rent('ali', 'Z', 0)).toThrow(RentalError);
  });

  it('rent boş istasyonda RentalError fırlatır', () => {
    const br = new BikeRental({ A: { capacity: 2, bikes: [] } });
    expect(() => br.rent('ali', 'A', 0)).toThrow(RentalError);
  });

  it('elinde bisiklet olan kullanıcı rent çağırırsa RentalError fırlatır', () => {
    const br = one();
    br.rent('ali', 'A', 0);
    expect(() => br.rent('ali', 'B', 1)).toThrow(RentalError);
  });

  it('rent hata verdiğinde istasyondaki bisikletler değişmez', () => {
    const br = one();
    br.rent('ali', 'A', 0);
    expect(() => br.rent('ali', 'A', 1)).toThrow(RentalError);
    expect(br.bikesAt('A')).toEqual(['b2']);
  });

  it('bikesAt tanınmayan istasyonda RentalError fırlatır', () => {
    expect(() => one().bikesAt('Z')).toThrow(RentalError);
  });
});

describe('iade', () => {
  it('giveBack bisikleti istasyona ekler ve bikesAt alfabetik sırada gösterir', () => {
    const br = one();
    br.rent('ali', 'A', 0);
    br.giveBack('ali', 'A', 5);
    expect(br.bikesAt('A')).toEqual(['b1', 'b2']);
  });

  it('giveBack tanınmayan istasyonda RentalError fırlatır', () => {
    const br = one();
    br.rent('ali', 'A', 0);
    expect(() => br.giveBack('ali', 'Z', 5)).toThrow(RentalError);
  });

  it('giveBack dolu istasyonda (bisiklet sayısı kapasiteye eşit) RentalError fırlatır', () => {
    const br = new BikeRental({ A: { capacity: 1, bikes: ['x'] }, B: { capacity: 1, bikes: ['y'] } });
    br.rent('u', 'A', 0);
    expect(() => br.giveBack('u', 'B', 10)).toThrow(RentalError);
  });

  it('dolu istasyon hatasından sonra kullanıcı bisikletini hâlâ taşır', () => {
    const br = one();
    br.rent('u', 'A', 0);
    br.rent('v', 'A', 0);
    br.giveBack('v', 'B', 5);
    expect(() => br.giveBack('u', 'B', 10)).toThrow(RentalError);
    expect(br.giveBack('u', 'A', 10)).toBe(0);
    expect(br.bikesAt('A')).toEqual(['b1']);
  });

  it('elinde bisiklet olmayan kullanıcının giveBack çağrısı RentalError fırlatır', () => {
    expect(() => one().giveBack('u', 'A', 0)).toThrow(RentalError);
  });

  it('giveBack kiralama dakikasından önceki bir dakikada RentalError fırlatır', () => {
    const br = one();
    br.rent('u', 'A', 10);
    expect(() => br.giveBack('u', 'A', 9)).toThrow(RentalError);
  });

  it('giveBack kiralama dakikasıyla aynı dakikada yapılırsa kabul edilir ve 0 döner', () => {
    const br = one();
    br.rent('u', 'A', 10);
    expect(br.giveBack('u', 'A', 10)).toBe(0);
  });

  it('20 dakikalık sürüşte giveBack 0 döner', () => {
    expect(rideFee(20)).toBe(0);
  });

  it('giveBack döndürdüğü ücret balance a eklenir', () => {
    const br = new BikeRental({ A: { capacity: 1, bikes: ['x'] } });
    br.rent('u', 'A', 0);
    const fee = br.giveBack('u', 'A', 31);
    expect(br.balance('u')).toBe(fee);
    expect(fee).toBe(750);
  });
});

describe('ücret', () => {
  it('T=30 dakikalık sürüşte ücret 0 dır', () => {
    expect(rideFee(30)).toBe(0);
  });

  it('T=31 dakikalık sürüşte ücret 750 dir', () => {
    expect(rideFee(31)).toBe(750);
  });

  it('T=45 dakikalık sürüşte ücret 750 dir', () => {
    expect(rideFee(45)).toBe(750);
  });

  it('T=46 dakikalık sürüşte ücret 1500 dür', () => {
    expect(rideFee(46)).toBe(1500);
  });

  it('T=60 dakikalık sürüşte ücret 1500 dür', () => {
    expect(rideFee(60)).toBe(1500);
  });

  it('T=120 dakikalık sürüşte ücret 4500 dür ceza eklenmez', () => {
    expect(rideFee(120)).toBe(4500);
  });

  it('T=121 dakikalık sürüşte ücret 7750 dir', () => {
    expect(rideFee(121)).toBe(7750);
  });

  it('T=135 dakikalık sürüşte ücret 7750 dir', () => {
    expect(rideFee(135)).toBe(7750);
  });

  it('T=136 dakikalık sürüşte ücret 8500 dür kısım 6000 ile sınırlanır', () => {
    expect(rideFee(136)).toBe(8500);
  });

  it('T=300 dakikalık sürüşte ücret 8500 dür', () => {
    expect(rideFee(300)).toBe(8500);
  });
});

describe('bakiye', () => {
  it('balance hiç sürmemiş kullanıcı için 0 dır', () => {
    expect(one().balance('nobody')).toBe(0);
  });

  it('balance bisiklet elindeyken henüz bırakılmadıysa 0 dır', () => {
    const br = one();
    br.rent('u', 'A', 0);
    expect(br.balance('u')).toBe(0);
  });
});

describe('zincir', () => {
  it('zincir: 20 dakikada bırakıp 25 te kiralayan kullanıcı 45 te bırakınca 750 alır', () => {
    const br = one();
    br.rent('u', 'A', 0);
    expect(br.giveBack('u', 'A', 20)).toBe(0);
    br.rent('u', 'A', 25);
    expect(br.giveBack('u', 'A', 45)).toBe(750);
  });

  it('zincir: son bırakıştan tam 10 dakika sonra kiralama aynı zincire girer ve ücret 1500 olur', () => {
    const br = one();
    br.rent('u', 'A', 0);
    br.giveBack('u', 'A', 20);
    br.rent('u', 'A', 30);
    expect(br.giveBack('u', 'A', 60)).toBe(1500);
  });

  it('zincir: son bırakıştan 11 dakika sonraki kiralama yeni zincir başlatır ve ücret 750 olur', () => {
    const br = one();
    br.rent('u', 'A', 0);
    br.giveBack('u', 'A', 20);
    br.rent('u', 'A', 31);
    expect(br.giveBack('u', 'A', 62)).toBe(750);
  });

  it('zincir: önceki ödemeler çıkarılır, ikinci sürüşte 1500 döner ve balance 2250 olur', () => {
    const br = one();
    br.rent('u', 'A', 0);
    expect(br.giveBack('u', 'A', 45)).toBe(750);
    br.rent('u', 'A', 50);
    expect(br.giveBack('u', 'A', 80)).toBe(1500);
    expect(br.balance('u')).toBe(2250);
  });

  it('zincir: aradaki bekleme süresi T ye eklenmez, 10 ve 35 dakikalık sürüşler toplamı 45 tir ve ücret 750 dir', () => {
    const br = one();
    br.rent('u', 'A', 0);
    expect(br.giveBack('u', 'A', 10)).toBe(0);
    br.rent('u', 'A', 20);
    expect(br.giveBack('u', 'A', 55)).toBe(750);
  });

  it('zincir: toplam T 120 yi geçtiğinde 2500 ceza bir kez eklenir ve ikinci ödeme 4000 olur', () => {
    const br = one();
    br.rent('u', 'A', 0);
    expect(br.giveBack('u', 'B', 100)).toBe(3750);
    br.rent('u', 'B', 105);
    expect(br.giveBack('u', 'A', 130)).toBe(4000);
  });
});
