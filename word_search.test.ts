import { describe, it, expect } from 'vitest';
import { findWord } from './word_search';

describe('findWord', () => {
  it('soldan sağa yatay bir kelimenin ilk ve son harfinin konumunu [satır, sütun] olarak verir', () => {
    expect(findWord(['CAT', 'XXX'], 'CAT')).toEqual({ start: [0, 0], end: [0, 2] });
  });

  it('yukarıdan aşağı dikey bir kelimenin ilk ve son harfinin konumunu verir', () => {
    expect(findWord(['AXX', 'BXX', 'CXX'], 'ABC')).toEqual({ start: [0, 0], end: [2, 0] });
  });

  it('sol üstten sağ alta çapraz bir kelimeyi bulur', () => {
    expect(findWord(['AXX', 'XBX', 'XXC'], 'ABC')).toEqual({ start: [0, 0], end: [2, 2] });
  });

  it('sağ üstten sol alta çapraz bir kelimeyi bulur', () => {
    expect(findWord(['XXA', 'XBX', 'CXX'], 'ABC')).toEqual({ start: [0, 2], end: [2, 0] });
  });

  it('sağdan sola ters yazılmış yatay kelimeyi bulur (ilk harf en sağda)', () => {
    expect(findWord(['TAC'], 'CAT')).toEqual({ start: [0, 2], end: [0, 0] });
  });

  it('aşağıdan yukarı ters yazılmış dikey kelimeyi bulur (ilk harf en altta)', () => {
    expect(findWord(['T', 'A', 'C'], 'CAT')).toEqual({ start: [2, 0], end: [0, 0] });
  });

  it('sağ alttan sol üste ters okunan çapraz kelimeyi bulur', () => {
    expect(findWord(['CXX', 'XAX', 'XXT'], 'TAC')).toEqual({ start: [2, 2], end: [0, 0] });
  });

  it('sağ alttan sol üste doğru okunan çapraz kelimeyi bulur', () => {
    expect(findWord(['CXX', 'XAX', 'XXT'], 'CAT')).toEqual({ start: [0, 0], end: [2, 2] });
  });

  it('sol alttan sağ üste ters okunan (sağ üstten sol alta çapraz) kelimeyi bulur', () => {
    expect(findWord(['XXC', 'XAX', 'TXX'], 'TAC')).toEqual({ start: [2, 0], end: [0, 2] });
  });

  it('sol altta biten çapraz (sağ üstten sol alta) kelimeyi bulur', () => {
    expect(findWord(['XXC', 'XAX', 'TXX'], 'CAT')).toEqual({ start: [0, 2], end: [2, 0] });
  });

  it('kelime tabloda yoksa null döner', () => {
    expect(findWord(['CXT', 'XAX', 'XXX'], 'CAT')).toBeNull();
  });

  it('tablodan uzun kelime için null döner', () => {
    expect(findWord(['CAT'], 'CATS')).toBeNull();
  });

  it('kelime birden fazla yerde varsa en küçük satır, sonra en küçük sütundaki başlangıcı döner', () => {
    expect(findWord(['CATCAT'], 'CAT')).toEqual({ start: [0, 0], end: [0, 2] });
  });

  it('köşedeki (sağ alt) yatay kelimeyi doğru konumla bulur', () => {
    expect(findWord(['XXXX', 'XXXX', 'XXAT'], 'AT')).toEqual({ start: [2, 2], end: [2, 3] });
  });

  it('satır sayısı ile sütun sayısı farklı tabloda dikey kelimeyi bulur', () => {
    expect(findWord(['AB', 'CD', 'EF'], 'BD')).toEqual({ start: [0, 1], end: [1, 1] });
  });
});
