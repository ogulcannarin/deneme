import { describe, it, expect } from 'vitest';
import { buildInsert } from './r8_sql_builder';

describe('buildInsert', () => {
  it('buildInsert("users", { name: "a", age: 3 }) tam olarak { text: \'INSERT INTO "users" ("name", "age") VALUES ($1, $2)\', values: [\'a\', 3] } döndürür', () => {
    const result = buildInsert('users', { name: 'a', age: 3 });
    expect(result).toEqual({
      text: 'INSERT INTO "users" ("name", "age") VALUES ($1, $2)',
      values: ['a', 3],
    });
  });

  it('dönen nesne yalnız text ve values anahtarlarını içerir', () => {
    const result = buildInsert('users', { name: 'a' });
    expect(Object.keys(result).sort()).toEqual(['text', 'values']);
  });

  it('tablo adı çift tırnak içine alınır', () => {
    const result = buildInsert('my table', { a: 1 });
    expect(result.text.startsWith('INSERT INTO "my table" (')).toBe(true);
  });

  it('her sütun adı çift tırnak içine alınır', () => {
    const result = buildInsert('t', { first: 1, second: 2 });
    expect(result.text).toBe('INSERT INTO "t" ("first", "second") VALUES ($1, $2)');
  });

  it('tablo adı içindeki çift tırnak ikilenir', () => {
    const result = buildInsert('a"b', { x: 1 });
    expect(result.text).toContain('INSERT INTO "a""b" ("x")');
  });

  it('sütun adı içindeki çift tırnak ikilenir', () => {
    const result = buildInsert('t', { 'c"d': 1 });
    expect(result.text).toBe('INSERT INTO "t" ("c""d") VALUES ($1)');
  });

  it('sütunlar nesnenin anahtar sırasıyla yazılır ve values aynı sırada döner', () => {
    const result = buildInsert('t', { z: 1, a: 2, m: 3 });
    expect(result.text).toBe('INSERT INTO "t" ("z", "a", "m") VALUES ($1, $2, $3)');
    expect(result.values).toEqual([1, 2, 3]);
  });

  it('parametreler $1 den başlayarak beş sütun için $1..$5 olarak numaralanır', () => {
    const result = buildInsert('t', { a: 1, b: 2, c: 3, d: 4, e: 5 });
    expect(result.text).toBe('INSERT INTO "t" ("a", "b", "c", "d", "e") VALUES ($1, $2, $3, $4, $5)');
  });

  it('değerler metne hiç yazılmaz, yalnız values dizisinde döner', () => {
    const secret = "O'Brien; DROP TABLE users";
    const result = buildInsert('t', { name: secret });
    expect(result.text.includes(secret)).toBe(false);
    expect(result.values).toEqual([secret]);
  });

  it('null, 0 ve false değerleri olduğu gibi values dizisinde kalır', () => {
    const result = buildInsert('t', { a: null, b: 0, c: false, d: 'x' });
    expect(result.values).toEqual([null, 0, false, 'x']);
  });

  it('tek sütunlu satır için metin ve values doğru üretilir', () => {
    const result = buildInsert('t', { a: 5 });
    expect(result).toEqual({ text: 'INSERT INTO "t" ("a") VALUES ($1)', values: [5] });
  });

  it('values dizisinin uzunluğu sütun sayısına eşittir', () => {
    const result = buildInsert('t', { a: 1, b: 2, c: 3 });
    expect(result.values.length).toBe(3);
  });

  it('sütunu olmayan satır (boş nesne) için Error fırlatılır', () => {
    expect(() => buildInsert('users', {})).toThrow(Error);
  });
});
