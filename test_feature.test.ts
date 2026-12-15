import { describe, it, expect } from 'vitest';
import { toSnake, toCamel } from './case_convert';

describe('toSnake', () => {
  it('toSnake camelCase adını snake_case yapar: camelCase -> camel_case', () => {
    expect(toSnake('camelCase')).toBe('camel_case');
  });

  it('toSnake PascalCase adında baştaki büyük harfe alt çizgi koymaz: PascalCase -> pascal_case', () => {
    expect(toSnake('PascalCase')).toBe('pascal_case');
  });

  it('toSnake ardışık büyük harfleri tek tek ayırır: parseHTTP -> parse_h_t_t_p', () => {
    expect(toSnake('parseHTTP')).toBe('parse_h_t_t_p');
  });

  it('toSnake baştaki tek büyük harfi alt çizgisiz küçük harfe çevirir: Name -> name', () => {
    expect(toSnake('Name')).toBe('name');
  });

  it('toSnake tek büyük harfli girdiyi küçük harfe çevirir: A -> a', () => {
    expect(toSnake('A')).toBe('a');
  });

  it('toSnake rakamları olduğu gibi korur: version2Beta -> version2_beta', () => {
    expect(toSnake('version2Beta')).toBe('version2_beta');
  });

  it('toSnake sınır karakterlerini kabul eder: AZaz09 -> a_zaz09', () => {
    expect(toSnake('AZaz09')).toBe('a_zaz09');
  });

  it('toSnake tire içeren girdide RangeError fırlatır', () => {
    expect(() => toSnake('a-b')).toThrow(RangeError);
  });

  it('toSnake ASCII dışı harf içeren girdide RangeError fırlatır', () => {
    expect(() => toSnake('héllo')).toThrow(RangeError);
  });

  it('toSnake boş dize için boş dize döndürür', () => {
    expect(toSnake('')).toBe('');
  });
});

describe('toCamel', () => {
  it('toCamel snake_case adını camelCase yapar: snake_case -> snakeCase', () => {
    expect(toCamel('snake_case')).toBe('snakeCase');
  });

  it('toCamel birden çok parçayı birleştirir ve sonraki parçaların ilk harfini büyütür: a_b_c -> aBC', () => {
    expect(toCamel('a_b_c')).toBe('aBC');
  });

  it('toCamel ardışık alt çizgilerden oluşan boş parçaları atar: make__it -> makeIt', () => {
    expect(toCamel('make__it')).toBe('makeIt');
  });

  it('toCamel rakam içeren parçaları korur: page_2_size -> page2Size', () => {
    expect(toCamel('page_2_size')).toBe('page2Size');
  });

  it('toCamel sınır karakterlerini kabul eder: a_9 -> a9', () => {
    expect(toCamel('a_9')).toBe('a9');
  });

  it('toCamel tire içeren girdide RangeError fırlatır', () => {
    expect(() => toCamel('a-b')).toThrow(RangeError);
  });

  it('toCamel boşluk veya ASCII dışı karakter içeren girdide RangeError fırlatır', () => {
    expect(() => toCamel('a b')).toThrow(RangeError);
    expect(() => toCamel('ç_a')).toThrow(RangeError);
  });

  it('toCamel boş dize için boş dize döndürür', () => {
    expect(toCamel('')).toBe('');
  });
});
