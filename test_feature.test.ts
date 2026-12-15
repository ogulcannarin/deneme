import { describe, it, expect } from 'vitest';
import { toSnake, toCamel } from './case_convert';

describe('toSnake', () => {
  it('camelCase ad snake_case biçimine çevrilir: fooBar -> foo_bar', () => {
    expect(toSnake('fooBar')).toBe('foo_bar');
  });

  it('PascalCase ad snake_case biçimine çevrilir: PascalCase -> pascal_case', () => {
    expect(toSnake('PascalCase')).toBe('pascal_case');
  });

  it('baştaki büyük harfin önüne alt çizgi konmaz: Foo -> foo', () => {
    expect(toSnake('Foo')).toBe('foo');
  });

  it('baş dışındaki her büyük harfin önüne alt çizgi konur: fooBarBaz -> foo_bar_baz', () => {
    expect(toSnake('fooBarBaz')).toBe('foo_bar_baz');
  });

  it('sonucun tüm harfleri küçük harf olur: abcXYZ -> abc_x_y_z', () => {
    expect(toSnake('abcXYZ')).toBe('abc_x_y_z');
  });

  it('art arda büyük harfler tek tek ayrılır: parseHTTP -> parse_h_t_t_p', () => {
    expect(toSnake('parseHTTP')).toBe('parse_h_t_t_p');
  });

  it('rakam ve alt çizgi korunur: getV2_x -> get_v2_x', () => {
    expect(toSnake('getV2_x')).toBe('get_v2_x');
  });

  it('toSnake boş dize için boş dize döndürür', () => {
    expect(toSnake('')).toBe('');
  });

  it('toSnake ASCII harf, rakam ve alt çizgi dışında karakterde RangeError fırlatır', () => {
    expect(() => toSnake('fooBar-baz')).toThrow(RangeError);
    expect(() => toSnake('foo bar')).toThrow(RangeError);
    expect(() => toSnake('café')).toThrow(RangeError);
  });
});

describe('toCamel', () => {
  it('snake_case ad camelCase biçimine çevrilir: user_name -> userName', () => {
    expect(toCamel('user_name')).toBe('userName');
  });

  it('ilk parçanın harfleri küçük olur: Abc_def -> abcDef', () => {
    expect(toCamel('Abc_def')).toBe('abcDef');
  });

  it('sonraki her parçanın ilk harfi büyük olur: user_name_id -> userNameId', () => {
    expect(toCamel('user_name_id')).toBe('userNameId');
  });

  it('boş parçalar atılır: a__b -> aB', () => {
    expect(toCamel('a__b')).toBe('aB');
  });

  it('sondaki alt çizgiden oluşan boş parça atılır: a_b_ -> aB', () => {
    expect(toCamel('a_b_')).toBe('aB');
  });

  it('toCamel rakam ve alt çizgiyi kabul eder: v2_item -> v2Item', () => {
    expect(toCamel('v2_item')).toBe('v2Item');
  });

  it('toCamel boş dize için boş dize döndürür', () => {
    expect(toCamel('')).toBe('');
  });

  it('toCamel ASCII harf, rakam ve alt çizgi dışında karakterde RangeError fırlatır', () => {
    expect(() => toCamel('foo-bar')).toThrow(RangeError);
    expect(() => toCamel('foo bar')).toThrow(RangeError);
    expect(() => toCamel('café')).toThrow(RangeError);
  });
});
