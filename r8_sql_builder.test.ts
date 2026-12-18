import { describe, it, expect } from 'vitest';
import { buildInsert } from './r8_sql_builder';

describe('buildInsert', () => {
  it('returns the example text and values for table users and row { name: "a", age: 3 }', () => {
    const result = buildInsert('users', { name: 'a', age: 3 });
    expect(result.text).toBe('INSERT INTO "users" ("name", "age") VALUES ($1, $2)');
    expect(result.values).toEqual(['a', 3]);
  });

  it('returns an object whose text is a string and whose values is an array', () => {
    const result = buildInsert('users', { name: 'a' });
    expect(typeof result.text).toBe('string');
    expect(Array.isArray(result.values)).toBe(true);
  });

  it('wraps the table name in double quotes', () => {
    const result = buildInsert('orders', { id: 1 });
    expect(result.text.startsWith('INSERT INTO "orders" ')).toBe(true);
  });

  it('wraps each column name in double quotes', () => {
    const result = buildInsert('t', { alpha: 1, beta: 2 });
    expect(result.text).toBe('INSERT INTO "t" ("alpha", "beta") VALUES ($1, $2)');
  });

  it('doubles a double quote inside the table name', () => {
    const result = buildInsert('my"tbl', { id: 1 });
    expect(result.text).toBe('INSERT INTO "my""tbl" ("id") VALUES ($1)');
  });

  it('doubles a double quote inside a column name', () => {
    const result = buildInsert('t', { 'a"b': 1 });
    expect(result.text).toBe('INSERT INTO "t" ("a""b") VALUES ($1)');
  });

  it('lists columns in the key order of the row object', () => {
    const result = buildInsert('t', { b: 1, a: 2, c: 3 });
    expect(result.text).toBe('INSERT INTO "t" ("b", "a", "c") VALUES ($1, $2, $3)');
    expect(result.values).toEqual([1, 2, 3]);
  });

  it('returns values in column order matching the key order of the row', () => {
    const result = buildInsert('t', { z: 'last', a: 'first' });
    expect(result.values).toEqual(['last', 'first']);
  });

  it('numbers placeholders $1 through $n in column order for three columns', () => {
    const result = buildInsert('t', { a: 1, b: 2, c: 3 });
    expect(result.text).toContain('VALUES ($1, $2, $3)');
  });

  it('builds a single-column insert with placeholder $1', () => {
    const result = buildInsert('t', { x: 1 });
    expect(result.text).toBe('INSERT INTO "t" ("x") VALUES ($1)');
    expect(result.values).toEqual([1]);
  });

  it('never writes a value into the text and returns it only in values', () => {
    const dangerous = "x'; DROP TABLE users; --";
    const result = buildInsert('t', { note: dangerous });
    expect(result.text).not.toContain(dangerous);
    expect(result.text).not.toContain('DROP');
    expect(result.values).toEqual([dangerous]);
  });

  it('never writes numeric values into the text', () => {
    const result = buildInsert('t', { age: 4242 });
    expect(result.text).not.toContain('4242');
    expect(result.values).toEqual([4242]);
  });

  it('keeps each value unchanged in its position in values', () => {
    const result = buildInsert('t', { name: 'bob', age: 30, active: true });
    expect(result.values).toEqual(['bob', 30, true]);
  });

  it('throws an Error for a row with no columns', () => {
    expect(() => buildInsert('users', {})).toThrow(Error);
  });
});
