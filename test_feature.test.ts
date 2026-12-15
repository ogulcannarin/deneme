import { describe, it, expect } from 'vitest';
import { topoSort } from './topo_order';

function errorOf(f: () => unknown): unknown {
  try {
    f();
  } catch (e) {
    return e;
  }
  return undefined;
}

describe('topoSort', () => {
  it('boş bağımlılık nesnesi boş dizi döndürür', () => {
    expect(topoSort({})).toEqual([]);
  });

  it('zincirde her düğüm bağımlılığından sonra gelir: {b:[a], c:[b]} sonucu [a, b, c]', () => {
    expect(topoSort({ b: ['a'], c: ['b'] })).toEqual(['a', 'b', 'c']);
  });

  it('yalnızca bağımlılık listelerinde geçen düğüm de sonuca bir kez eklenir: {a:[x]} sonucu [x, a]', () => {
    expect(topoSort({ a: ['x'] })).toEqual(['x', 'a']);
  });

  it('her düğüm sonuçta tam bir kez yer alır (anahtarlar ve listedeki düğümler)', () => {
    const result = topoSort({ c: ['a', 'b'], b: ['a'] });
    expect(result).toEqual(['a', 'b', 'c']);
    expect(new Set(result).size).toBe(result.length);
  });

  it('elmas bağımlılıkta her düğüm tüm bağımlılıklarından sonra gelir', () => {
    const deps = { d: ['b', 'c'], b: ['a'], c: ['a'] };
    const result = topoSort(deps);
    expect(result.length).toBe(4);
    expect(result.indexOf('a')).toBeLessThan(result.indexOf('b'));
    expect(result.indexOf('a')).toBeLessThan(result.indexOf('c'));
    expect(result.indexOf('b')).toBeLessThan(result.indexOf('d'));
    expect(result.indexOf('c')).toBeLessThan(result.indexOf('d'));
  });

  it('aynı anda hazır düğümlerde alfabetik olarak en küçük önce gelir: {c:[], a:[], b:[]} sonucu [a, b, c]', () => {
    expect(topoSort({ c: [], a: [], b: [] })).toEqual(['a', 'b', 'c']);
  });

  it('bağımlılık hazır olduktan sonra alfabetik sırada yerini alır: {b:[z], a:[]} sonucu [a, z, b]', () => {
    expect(topoSort({ b: ['z'], a: [] })).toEqual(['a', 'z', 'b']);
  });

  it('döngü RangeError fırlatır: {a:[b], b:[a]}', () => {
    const err = errorOf(() => topoSort({ a: ['b'], b: ['a'] }));
    expect(err).toBeInstanceOf(RangeError);
  });

  it('döngünün hata mesajı cycle kelimesini içerir', () => {
    const err = errorOf(() => topoSort({ a: ['b'], b: ['a'] }));
    expect(err).toBeInstanceOf(RangeError);
    expect((err as Error).message).toContain('cycle');
  });

  it('kendine bağımlı düğüm RangeError fırlatır: {a:[a]}', () => {
    const err = errorOf(() => topoSort({ a: ['a'] }));
    expect(err).toBeInstanceOf(RangeError);
  });

  it('uzun döngü (a, b, c) yanında asiklik düğümler olsa da RangeError fırlatır', () => {
    const err = errorOf(() => topoSort({ x: [], a: ['b'], b: ['c'], c: ['a'] }));
    expect(err).toBeInstanceOf(RangeError);
  });

  it('girdi nesnesi sıralamadan sonra değişmez', () => {
    const deps: Record<string, string[]> = { b: ['a'], c: ['b', 'a'] };
    const before = JSON.stringify(deps);
    expect(topoSort(deps)).toEqual(['a', 'b', 'c']);
    expect(JSON.stringify(deps)).toBe(before);
  });

  it('aynı girdi her çağrıda aynı sonucu verir', () => {
    const deps = { d: ['b', 'c'], b: ['a'], c: ['a'], e: [] };
    const first = topoSort(deps);
    expect(first.length).toBe(5);
    expect(topoSort(deps)).toEqual(first);
  });
});
