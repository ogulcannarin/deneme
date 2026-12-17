import { describe, it, expect } from 'vitest';
import { toSnake, toCamel } from './label_case';

describe('toSnake', () => {
  it('toSnake camelCase adını snake_case yapar: her büyük harften önce _ konur ve tüm harfler küçük olur (userName -> user_name)', () => {
    expect(toSnake('userName')).toBe('user_name');
  });

  it('toSnake PascalCase adında baştaki büyük harfe _ koymaz (UserName -> user_name)', () => {
    expect(toSnake('UserName')).toBe('user_name');
  });

  it('toSnake art arda büyük harfleri tek tek ayırır: parseHTTP -> parse_h_t_t_p', () => {
    expect(toSnake('parseHTTP')).toBe('parse_h_t_t_p');
  });

  it('toSnake girdideki mevcut _ karakterlerini korur ve büyük harften önce ayrıca _ ekler: foo_Bar -> foo__bar', () => {
    expect(toSnake('foo_Bar')).toBe('foo__bar');
  });

  it('toSnake rakamları olduğu gibi bırakır: item2Name -> item2_name', () => {
    expect(toSnake('item2Name')).toBe('item2_name');
  });

  it('toSnake boş dizeye boş dize döndürür', () => {
    expect(toSnake('')).toBe('');
  });

  it('toSnake ASCII harf, rakam ve _ dışında karakter içeren girdide RangeError fırlatır (foo-bar)', () => {
    expect(() => toSnake('foo-bar')).toThrow(RangeError);
  });

  it('toSnake boşluk içeren girdide RangeError fırlatır (foo bar)', () => {
    expect(() => toSnake('foo bar')).toThrow(RangeError);
  });

  it('toSnake ASCII dışı harf içeren girdide RangeError fırlatır (añ)', () => {
    expect(() => toSnake('a\u00f1')).toThrow(RangeError);
  });
});

describe('toCamel', () => {
  it('toCamel snake_case adını camelCase yapar: foo_bar -> fooBar', () => {
    expect(toCamel('foo_bar')).toBe('fooBar');
  });

  it('toCamel ilk parçayı küçük harfe çevirir: FOO_bar -> fooBar', () => {
    expect(toCamel('FOO_bar')).toBe('fooBar');
  });

  it('toCamel sonraki parçalarda ilk harf dışını olduğu gibi bırakır: foo_BAR -> fooBAR', () => {
    expect(toCamel('foo_BAR')).toBe('fooBAR');
  });

  it('toCamel art arda _ ile oluşan boş parçaları atar: foo__bar -> fooBar', () => {
    expect(toCamel('foo__bar')).toBe('fooBar');
  });

  it('toCamel birden fazla art arda _ içeren girdide de boş parçaları atar: a___b_c -> aBC', () => {
    expect(toCamel('a___b_c')).toBe('aBC');
  });

  it('toCamel rakamla başlayan sonraki parçada ilk karakteri değiştirmez: a_1 -> a1', () => {
    expect(toCamel('a_1')).toBe('a1');
  });

  it('toCamel boş dizeye boş dize döndürür', () => {
    expect(toCamel('')).toBe('');
  });

  it('toCamel ASCII harf, rakam ve _ dışında karakter içeren girdide RangeError fırlatır (foo-bar)', () => {
    expect(() => toCamel('foo-bar')).toThrow(RangeError);
  });

  it('toCamel boşluk içeren girdide RangeError fırlatır (foo bar)', () => {
    expect(() => toCamel('foo bar')).toThrow(RangeError);
  });

  it('toCamel ASCII dışı harf içeren girdide RangeError fırlatır (añ)', () => {
    expect(() => toCamel('a\u00f1')).toThrow(RangeError);
  });
});
