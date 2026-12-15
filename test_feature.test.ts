import { describe, it, expect } from 'vitest';
import { toSnake, toCamel } from './case_convert';

describe('toSnake', () => {
  it('toSnake: camelCase adı her büyük harften önce _ koyar ve küçük harfe çevirir: fooBar -> foo_bar', () => {
    expect(toSnake('fooBar')).toBe('foo_bar');
  });

  it('toSnake: PascalCase adda baştaki büyük harften önce _ konmaz: FooBar -> foo_bar', () => {
    expect(toSnake('FooBar')).toBe('foo_bar');
  });

  it('toSnake: ardışık büyük harfler tek tek ayrılır: parseHTTP -> parse_h_t_t_p', () => {
    expect(toSnake('parseHTTP')).toBe('parse_h_t_t_p');
  });

  it('toSnake: rakamlar olduğu gibi kalır ve büyük harften önce _ konur: item2Count -> item2_count', () => {
    expect(toSnake('item2Count')).toBe('item2_count');
  });

  it('toSnake: büyük harf içermeyen ad küçük harfle aynen döner: foo -> foo', () => {
    expect(toSnake('foo')).toBe('foo');
  });

  it('toSnake: ASCII harf, rakam ve _ içeren ad hata fırlatmaz: aB_c -> a_b_c', () => {
    expect(toSnake('aB_c')).toBe('a_b_c');
  });

  it('toSnake: ASCII harf, rakam ve _ dışında karakter içeren ad RangeError fırlatır: foo-bar', () => {
    expect(() => toSnake('foo-bar')).toThrow(RangeError);
  });

  it('toSnake: ASCII dışı harf içeren ad RangeError fırlatır: héllo', () => {
    expect(() => toSnake('héllo')).toThrow(RangeError);
  });

  it('toSnake: boş dize boş dize döndürür', () => {
    expect(toSnake('')).toBe('');
  });
});

describe('toCamel', () => {
  it('toCamel: snake_case parçalarının ilki küçük, sonrakilerin ilk harfi büyük olur: foo_bar_baz -> fooBarBaz', () => {
    expect(toCamel('foo_bar_baz')).toBe('fooBarBaz');
  });

  it('toCamel: ardışık _ ile oluşan boş parça atılır: foo__bar -> fooBar', () => {
    expect(toCamel('foo__bar')).toBe('fooBar');
  });

  it('toCamel: baştaki _ ile oluşan boş parça atılır: _foo_bar -> fooBar', () => {
    expect(toCamel('_foo_bar')).toBe('fooBar');
  });

  it('toCamel: _ içermeyen küçük harfli ad aynen döner: foo -> foo', () => {
    expect(toCamel('foo')).toBe('foo');
  });

  it('toCamel: ASCII harf, rakam ve _ dışında karakter içeren ad RangeError fırlatır: foo-bar', () => {
    expect(() => toCamel('foo-bar')).toThrow(RangeError);
  });

  it('toCamel: boşluk içeren ad RangeError fırlatır: foo bar', () => {
    expect(() => toCamel('foo bar')).toThrow(RangeError);
  });

  it('toCamel: boş dize boş dize döndürür', () => {
    expect(toCamel('')).toBe('');
  });
});
