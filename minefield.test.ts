import { describe, it, expect } from 'vitest';
import { Minefield } from './minefield';
import type { Status } from './minefield';

describe('kurulum', () => {
  it('Tahta 1x1 ve mayınsız olabilir; yeni oyun playing ile başlar, bayrak yoktur ve view tek satır # verir', () => {
    const g = new Minefield(1, 1, []);
    const s: Status = g.status();
    expect(s).toBe('playing');
    expect(g.minesLeft()).toBe(0);
    expect(g.view()).toEqual(['#']);
  });

  it('Mayınlar tam verilen konumlardır: minesLeft mayın sayısına eşittir ve tahta başta tamamen kapalıdır', () => {
    const g = new Minefield(3, 2, [[0, 0], [2, 1]]);
    expect(g.minesLeft()).toBe(2);
    expect(g.view()).toEqual(['###', '###']);
  });

  it('Genişlik ya da yükseklik tam sayı değilse ya da birden küçükse RangeError fırlatılır', () => {
    expect(() => new Minefield(0, 3, [])).toThrow(RangeError);
    expect(() => new Minefield(3, 0, [])).toThrow(RangeError);
    expect(() => new Minefield(-1, 2, [])).toThrow(RangeError);
    expect(() => new Minefield(2.5, 2, [])).toThrow(RangeError);
    expect(() => new Minefield(2, 1.5, [])).toThrow(RangeError);
  });

  it('Tahta dışında bir mayın verilirse RangeError fırlatılır', () => {
    expect(() => new Minefield(2, 2, [[2, 0]])).toThrow(RangeError);
    expect(() => new Minefield(2, 2, [[0, 2]])).toThrow(RangeError);
    expect(() => new Minefield(2, 2, [[-1, 0]])).toThrow(RangeError);
  });

  it('Aynı konumun iki kez mayın olarak verilmesi RangeError fırlatır', () => {
    expect(() => new Minefield(3, 3, [[1, 1], [1, 1]])).toThrow(RangeError);
  });

  it('Bütün hücrelerin mayın olduğu tahta RangeError fırlatır; tek mayınsız hücre kalan tahta kabul edilir', () => {
    expect(() => new Minefield(2, 1, [[0, 0], [1, 0]])).toThrow(RangeError);
    expect(() => new Minefield(2, 1, [[0, 0]])).not.toThrow();
  });
});

describe('konum', () => {
  it('[0,0] sol üst köşedir; view ilk eleman en üst satır, her satırın ilk karakteri en soldaki hücredir', () => {
    const g = new Minefield(3, 3, [[2, 0]]);
    expect(g.open(0, 0)).toBe('won');
    expect(g.view()).toEqual(['01#', '011', '000']);
  });

  it('Tahta dışındaki konum open, toggleFlag ve openAround için RangeError fırlatır', () => {
    const g = new Minefield(3, 3, [[2, 2]]);
    expect(() => g.open(3, 0)).toThrow(RangeError);
    expect(() => g.open(0, -1)).toThrow(RangeError);
    expect(() => g.toggleFlag(3, 3)).toThrow(RangeError);
    expect(() => g.toggleFlag(0, -1)).toThrow(RangeError);
    expect(() => g.openAround(3, 1)).toThrow(RangeError);
    expect(() => g.openAround(1, -1)).toThrow(RangeError);
  });

  it('Sağ alt köşe, yani [genişlik-1, yükseklik-1], geçerli bir konumdur ve açılabilir', () => {
    const g = new Minefield(3, 3, [[0, 0]]);
    expect(() => g.open(2, 2)).not.toThrow();
    expect(g.view()[2][2]).toBe('0');
  });
});

describe('open', () => {
  it('Mayını açmak oyunu kaybettirir; open lost döner ve status lost olur', () => {
    const g = new Minefield(3, 1, [[2, 0]]);
    expect(g.open(2, 0)).toBe('lost');
    expect(g.status()).toBe('lost');
  });

  it('Yanında mayın olan güvenli hücre yalnızca kendi sayısını gösterir; başka hücre açılmaz', () => {
    const g = new Minefield(3, 3, [[2, 0]]);
    expect(g.open(1, 1)).toBe('playing');
    expect(g.view()).toEqual(['###', '#1#', '###']);
  });

  it('Yanında mayını olmayan hücre 8 komşusunu açar ve bu, sıfır olan hücrelerden zincirleme yayılır', () => {
    const g = new Minefield(5, 1, [[4, 0]]);
    expect(g.open(0, 0)).toBe('won');
    expect(g.view()).toEqual(['0001#']);
  });

  it('Yayılma sırasında bayraklı komşu açılmaz', () => {
    const g = new Minefield(5, 1, [[4, 0]]);
    g.toggleFlag(2, 0);
    g.open(0, 0);
    expect(g.view()).toEqual(['00F##']);
  });

  it('Zaten açık hücreyi tekrar açmak hiçbir şeyi değiştirmez', () => {
    const g = new Minefield(3, 3, [[2, 0]]);
    g.open(1, 1);
    const before = g.view();
    expect(g.open(1, 1)).toBe('playing');
    expect(g.view()).toEqual(before);
    expect(g.view()).toEqual(['###', '#1#', '###']);
  });

  it('Bayraklı hücreyi açmak hiçbir şeyi değiştirmez', () => {
    const g = new Minefield(3, 1, [[2, 0]]);
    g.toggleFlag(0, 0);
    expect(g.open(0, 0)).toBe('playing');
    expect(g.view()).toEqual(['F##']);
  });

  it('Oyun ancak son mayınsız hücre açılınca won olur; öncesinde playing döner', () => {
    const g = new Minefield(3, 1, [[1, 0]]);
    expect(g.open(0, 0)).toBe('playing');
    expect(g.open(2, 0)).toBe('won');
  });
});

describe('toggleFlag', () => {
  it('Kapalı hücreye bayrak konur ve true döner; ikinci çağrı bayrağı kaldırır ve false döner', () => {
    const g = new Minefield(3, 1, [[2, 0]]);
    expect(g.toggleFlag(0, 0)).toBe(true);
    expect(g.minesLeft()).toBe(0);
    expect(g.view()).toEqual(['F##']);
    expect(g.toggleFlag(0, 0)).toBe(false);
    expect(g.minesLeft()).toBe(1);
    expect(g.view()).toEqual(['###']);
  });

  it('Açık hücrede toggleFlag hiçbir şey yapmaz ve false döner', () => {
    const g = new Minefield(3, 1, [[2, 0]]);
    g.open(0, 0);
    expect(g.toggleFlag(0, 0)).toBe(false);
    expect(g.view()).toEqual(['01#']);
    expect(g.minesLeft()).toBe(1);
  });

  it('minesLeft mayın sayısı eksi bayrak sayısıdır ve negatif olabilir', () => {
    const g = new Minefield(2, 1, [[0, 0]]);
    expect(g.minesLeft()).toBe(1);
    expect(g.toggleFlag(0, 0)).toBe(true);
    expect(g.toggleFlag(1, 0)).toBe(true);
    expect(g.minesLeft()).toBe(-1);
  });
});

describe('openAround', () => {
  it('Açık hücrenin yanındaki bayrak sayısı komşu mayın sayısına eşitse bayraksız kapalı komşular açılır', () => {
    const g = new Minefield(3, 3, [[0, 0]]);
    g.open(1, 0);
    g.toggleFlag(0, 0);
    expect(g.openAround(1, 0)).toBe('won');
    expect(g.view()).toEqual(['F10', '110', '000']);
  });

  it('Bayrak sayısı komşu mayın sayısından farklıysa openAround hiçbir şey yapmaz', () => {
    const g = new Minefield(3, 3, [[0, 0]]);
    g.open(1, 0);
    g.toggleFlag(2, 2);
    expect(g.openAround(1, 0)).toBe('playing');
    expect(g.view()).toEqual(['#1#', '###', '##F']);
  });

  it('openAround kapalı bir hücrede hiçbir şey yapmaz', () => {
    const g = new Minefield(3, 3, [[0, 0]]);
    g.toggleFlag(0, 0);
    expect(g.openAround(1, 0)).toBe('playing');
    expect(g.view()).toEqual(['F##', '###', '###']);
  });

  it('Yanında mayın olmayan açık hücrede openAround hiçbir şey yapmaz', () => {
    const g = new Minefield(5, 1, [[4, 0]]);
    g.toggleFlag(1, 0);
    g.open(0, 0);
    expect(g.openAround(0, 0)).toBe('playing');
    expect(g.view()).toEqual(['0F###']);
  });

  it('Yanlış bayrak yüzünden openAround bir mayın açarsa oyun kaybedilir ve diğer komşular yine açılır', () => {
    const g = new Minefield(3, 3, [[0, 0], [2, 2]]);
    g.open(1, 0);
    g.toggleFlag(0, 1);
    expect(g.openAround(1, 0)).toBe('lost');
    expect(g.status()).toBe('lost');
    expect(g.view()).toEqual(['*10', 'F21', '##*']);
  });
});

describe('oyun bittikten sonra', () => {
  it('Kayıptan sonra open, toggleFlag ve openAround hiçbir şeyi değiştirmez; durum lost kalır', () => {
    const g = new Minefield(3, 1, [[0, 0]]);
    g.open(0, 0);
    expect(g.view()).toEqual(['*##']);
    expect(g.open(2, 0)).toBe('lost');
    expect(g.toggleFlag(2, 0)).toBe(false);
    expect(g.openAround(0, 0)).toBe('lost');
    expect(g.view()).toEqual(['*##']);
    expect(g.minesLeft()).toBe(1);
  });

  it('Kayıptan sonra toggleFlag bayrağın mevcut durumunu döner ve onu değiştirmez', () => {
    const g = new Minefield(3, 1, [[0, 0]]);
    expect(g.toggleFlag(2, 0)).toBe(true);
    g.open(0, 0);
    expect(g.toggleFlag(2, 0)).toBe(true);
    expect(g.toggleFlag(2, 0)).toBe(true);
    expect(g.minesLeft()).toBe(0);
    expect(g.view()).toEqual(['*#F']);
  });

  it('Kazanıldıktan sonra open, toggleFlag ve openAround hiçbir şeyi değiştirmez; açılmamış mayın # olarak kalır', () => {
    const g = new Minefield(2, 1, [[1, 0]]);
    expect(g.open(0, 0)).toBe('won');
    expect(g.toggleFlag(1, 0)).toBe(false);
    expect(g.minesLeft()).toBe(1);
    expect(g.openAround(0, 0)).toBe('won');
    expect(g.view()).toEqual(['1#']);
  });

  it('Kayıptan sonra açılmamış ve bayraksız her mayın view de * görünür', () => {
    const g = new Minefield(3, 1, [[0, 0], [2, 0]]);
    expect(g.open(0, 0)).toBe('lost');
    expect(g.view()).toEqual(['*#*']);
  });

  it('Kayıptan sonra bayraklı bir mayın * değil F olarak görünür', () => {
    const g = new Minefield(3, 1, [[0, 0], [2, 0]]);
    g.toggleFlag(2, 0);
    g.open(0, 0);
    expect(g.view()).toEqual(['*#F']);
  });

  it('Kayıptan sonra mayın olmayan yanlış bayrak F olarak görünür', () => {
    const g = new Minefield(3, 1, [[0, 0]]);
    g.toggleFlag(1, 0);
    g.open(0, 0);
    expect(g.view()).toEqual(['*F#']);
  });
});

describe('status', () => {
  it('status yeni oyunda playing, kazanınca won döner', () => {
    const g = new Minefield(2, 1, [[1, 0]]);
    expect(g.status()).toBe('playing');
    g.open(0, 0);
    expect(g.status()).toBe('won');
  });
});
