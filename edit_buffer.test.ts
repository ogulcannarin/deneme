import { describe, it, expect } from 'vitest';
import { EditBuffer } from './edit_buffer';

describe('kurulum', () => {
  it('metin verilmezse tampon boş ve imleç 0 olur', () => {
    const b = new EditBuffer();
    expect(b.text()).toBe('');
    expect(b.cursor()).toBe(0);
  });

  it('verilen metinle tampon kurulur ve imleç metnin sonunda başlar', () => {
    const b = new EditBuffer('abc');
    expect(b.text()).toBe('abc');
    expect(b.cursor()).toBe(3);
  });

  it('yeni tamponda undo false döner', () => {
    expect(new EditBuffer('abc').undo()).toBe(false);
  });

  it('yeni tamponda redo false döner', () => {
    expect(new EditBuffer('abc').redo()).toBe(false);
  });
});

describe('insert', () => {
  it('insert imleçteki yere ekler ve imleci eklenen metnin sonuna taşır', () => {
    const b = new EditBuffer('ac');
    b.moveTo(1);
    b.insert('b');
    expect(b.text()).toBe('abc');
    expect(b.cursor()).toBe(2);
  });

  it('insert boş metinle metni değiştirmez ve geri alma adımı oluşturmaz', () => {
    const b = new EditBuffer('x');
    b.insert('');
    expect(b.text()).toBe('x');
    expect(b.cursor()).toBe(1);
    expect(b.undo()).toBe(false);
  });

  it('boş insert iki insert arasında grubu böler', () => {
    const b = new EditBuffer();
    b.insert('a');
    b.insert('');
    b.insert('b');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('a');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('');
    expect(b.undo()).toBe(false);
  });

  it('arka arkaya insert tek geri alma adımıdır', () => {
    const b = new EditBuffer();
    b.insert('a');
    b.insert('b');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('');
    expect(b.undo()).toBe(false);
  });
});

describe('backspace', () => {
  it('backspace varsayılan olarak imlecin önündeki bir karakteri siler', () => {
    const b = new EditBuffer('abc');
    b.backspace();
    expect(b.text()).toBe('ab');
    expect(b.cursor()).toBe(2);
  });

  it('backspace n karakter siler', () => {
    const b = new EditBuffer('abcdef');
    b.backspace(3);
    expect(b.text()).toBe('abc');
    expect(b.cursor()).toBe(3);
  });

  it('backspace elde olandan fazlasını istediğinde eldeki kadar siler', () => {
    const b = new EditBuffer('abcd');
    b.moveTo(2);
    b.backspace(10);
    expect(b.text()).toBe('cd');
    expect(b.cursor()).toBe(0);
  });

  it('imleç başta iken backspace hiçbir şey yapmaz ve adım oluşturmaz', () => {
    const b = new EditBuffer('ab');
    b.moveTo(0);
    b.backspace();
    expect(b.text()).toBe('ab');
    expect(b.undo()).toBe(false);
  });

  it('backspace imlecin sonrasındaki karakterleri silmez', () => {
    const b = new EditBuffer('abc');
    b.moveTo(1);
    b.backspace();
    expect(b.text()).toBe('bc');
    expect(b.cursor()).toBe(0);
  });

  it('arka arkaya backspace tek geri alma adımıdır', () => {
    const b = new EditBuffer('abcd');
    b.backspace();
    b.backspace();
    expect(b.text()).toBe('ab');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('abcd');
    expect(b.cursor()).toBe(4);
    expect(b.undo()).toBe(false);
  });

  it('backspace sonrası insert ayrı geri alma adımıdır', () => {
    const b = new EditBuffer('ab');
    b.backspace();
    b.insert('x');
    expect(b.text()).toBe('ax');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('a');
    expect(b.cursor()).toBe(1);
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('ab');
    expect(b.cursor()).toBe(2);
  });
});

describe('moveTo', () => {
  it('moveTo geçerli konuma imleci taşır', () => {
    const b = new EditBuffer('abc');
    b.moveTo(1);
    expect(b.cursor()).toBe(1);
  });

  it('moveTo 0 ve metin uzunluğunu kabul eder', () => {
    const b = new EditBuffer('abc');
    b.moveTo(0);
    expect(b.cursor()).toBe(0);
    b.moveTo(3);
    expect(b.cursor()).toBe(3);
  });

  it('moveTo aralık dışında RangeError fırlatır', () => {
    const b = new EditBuffer('abc');
    expect(() => b.moveTo(-1)).toThrow(RangeError);
    expect(() => b.moveTo(4)).toThrow(RangeError);
  });

  it('moveTo tam sayı olmayan konumda RangeError fırlatır', () => {
    const b = new EditBuffer('abc');
    expect(() => b.moveTo(1.5)).toThrow(RangeError);
    expect(() => b.moveTo(NaN)).toThrow(RangeError);
  });

  it('moveTo metni değiştirmez ve geri alma adımı oluşturmaz', () => {
    const b = new EditBuffer('abc');
    b.moveTo(1);
    expect(b.text()).toBe('abc');
    expect(b.undo()).toBe(false);
  });

  it('moveTo insert grubunu böler', () => {
    const b = new EditBuffer();
    b.insert('a');
    b.moveTo(0);
    b.insert('b');
    expect(b.text()).toBe('ba');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('a');
    expect(b.cursor()).toBe(0);
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('');
  });
});

describe('replaceAll', () => {
  it('replaceAll çakışmayan geçişleri soldan sağa değiştirir ve sayıyı döner', () => {
    const b = new EditBuffer('aaa');
    expect(b.replaceAll('aa', 'b')).toBe(1);
    expect(b.text()).toBe('ba');
    const c = new EditBuffer('aaaa');
    expect(c.replaceAll('aa', 'b')).toBe(2);
    expect(c.text()).toBe('bb');
  });

  it('replaceAll eşleşme yoksa 0 döner ve metni değiştirmez', () => {
    const b = new EditBuffer('abc');
    expect(b.replaceAll('x', 'y')).toBe(0);
    expect(b.text()).toBe('abc');
  });

  it('replaceAll search ile replacement aynıysa 0 döner', () => {
    const b = new EditBuffer('abc');
    expect(b.replaceAll('b', 'b')).toBe(0);
    expect(b.text()).toBe('abc');
  });

  it('replaceAll boş search için RangeError fırlatır', () => {
    const b = new EditBuffer('a');
    expect(() => b.replaceAll('', 'x')).toThrow(RangeError);
  });

  it('replaceAll imleci min(eski imleç, yeni uzunluk) yapar', () => {
    const b = new EditBuffer('aaaaaa');
    b.moveTo(5);
    b.replaceAll('aaaaaa', 'b');
    expect(b.text()).toBe('b');
    expect(b.cursor()).toBe(1);
    const c = new EditBuffer('abcdef');
    c.moveTo(2);
    c.replaceAll('f', 'ff');
    expect(c.text()).toBe('abcdeff');
    expect(c.cursor()).toBe(2);
  });

  it('replaceAll her zaman kendi başına bir geri alma adımıdır', () => {
    const b = new EditBuffer('aXbX');
    expect(b.replaceAll('X', 'y')).toBe(2);
    expect(b.replaceAll('y', 'z')).toBe(2);
    expect(b.text()).toBe('azbz');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('ayby');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('aXbX');
    expect(b.undo()).toBe(false);
  });

  it('değişmeyen replaceAll insert grubunu böler', () => {
    const b = new EditBuffer();
    b.insert('a');
    expect(b.replaceAll('z', 'q')).toBe(0);
    b.insert('b');
    expect(b.text()).toBe('ab');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('a');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('');
    expect(b.undo()).toBe(false);
  });

  it('replaceAll geri alındığında eski metni ve imleci geri getirir', () => {
    const b = new EditBuffer('abab');
    b.moveTo(2);
    b.replaceAll('ab', 'X');
    expect(b.text()).toBe('XX');
    expect(b.cursor()).toBe(2);
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('abab');
    expect(b.cursor()).toBe(2);
  });

  it('replaceAll yinelemesi sonucu tekrar uygular', () => {
    const b = new EditBuffer('abab');
    b.moveTo(2);
    b.replaceAll('ab', 'X');
    b.undo();
    expect(b.redo()).toBe(true);
    expect(b.text()).toBe('XX');
    expect(b.cursor()).toBe(2);
  });
});

describe('undo ve redo', () => {
  it('örnek senaryo beklenen metin ve imleçleri verir', () => {
    const b = new EditBuffer();
    b.insert('Hel');
    b.insert('lo');
    b.moveTo(0);
    b.insert('>> ');
    expect(b.text()).toBe('>> Hello');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('Hello');
    expect(b.cursor()).toBe(0);
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('');
    expect(b.redo()).toBe(true);
    expect(b.text()).toBe('Hello');
    expect(b.cursor()).toBe(5);
  });

  it('undo imleci de geri getirir ve redo ileri alır', () => {
    const b = new EditBuffer('ab');
    b.insert('c');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('ab');
    expect(b.cursor()).toBe(2);
    expect(b.redo()).toBe(true);
    expect(b.text()).toBe('abc');
    expect(b.cursor()).toBe(3);
    expect(b.redo()).toBe(false);
  });

  it('yeni düzenleme yineleme yığınını temizler', () => {
    const b = new EditBuffer('a');
    b.insert('b');
    b.undo();
    b.insert('c');
    expect(b.text()).toBe('ac');
    expect(b.redo()).toBe(false);
    expect(b.text()).toBe('ac');
  });

  it('değişmeyen replaceAll yineleme yığınını temizlemez', () => {
    const b = new EditBuffer('a');
    b.insert('b');
    b.undo();
    expect(b.replaceAll('z', 'y')).toBe(0);
    expect(b.redo()).toBe(true);
    expect(b.text()).toBe('ab');
    expect(b.cursor()).toBe(2);
  });

  it('backspace yineleme yığınını temizler', () => {
    const b = new EditBuffer('ab');
    b.insert('c');
    b.undo();
    b.backspace();
    expect(b.text()).toBe('a');
    expect(b.redo()).toBe(false);
  });

  it('metni değiştiren replaceAll yineleme yığınını temizler', () => {
    const b = new EditBuffer('ab');
    b.insert('c');
    b.undo();
    expect(b.replaceAll('a', 'A')).toBe(1);
    expect(b.redo()).toBe(false);
    expect(b.text()).toBe('Ab');
  });

  it('redo gruplamayı böler', () => {
    const b = new EditBuffer();
    b.insert('a');
    b.undo();
    b.redo();
    b.insert('b');
    expect(b.text()).toBe('ab');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('a');
    expect(b.undo()).toBe(true);
    expect(b.text()).toBe('');
  });
});
