import { describe, it, expect } from 'vitest';
import { PrefixIndex } from './prefix_index';

describe('PrefixIndex', () => {
  it('PrefixIndex is exported from the prefix_index module and starts empty', () => {
    const ix = new PrefixIndex();
    expect(ix.size()).toBe(0);
    expect(ix.complete('', 10)).toEqual([]);
  });

  it('the example from the request gives ["car","care"] for complete("ca",2) and 3 for countPrefix("car")', () => {
    const ix = new PrefixIndex();
    ix.add('car', 5); ix.add('cart', 3); ix.add('Care', 5); ix.add('dog', 9);
    expect(ix.complete('ca', 2)).toEqual(['car', 'care']);
    expect(ix.countPrefix('car')).toBe(3);
  });

  it('add stores a word lower-cased so weight finds it in any letter case', () => {
    const ix = new PrefixIndex();
    ix.add('Dog', 4);
    expect(ix.weight('dog')).toBe(4);
    expect(ix.weight('DOG')).toBe(4);
    expect(ix.complete('', 1)).toEqual(['dog']);
  });

  it('adding an existing word adds the new weight to its current weight', () => {
    const ix = new PrefixIndex();
    ix.add('cat', 2);
    ix.add('cat', 3);
    expect(ix.weight('cat')).toBe(5);
    expect(ix.size()).toBe(1);
  });

  it('adding a word in another letter case adds to the same stored word', () => {
    const ix = new PrefixIndex();
    ix.add('Cat', 2);
    ix.add('CAT', 3);
    expect(ix.weight('cat')).toBe(5);
    expect(ix.size()).toBe(1);
  });

  it('add accepts weight 1 as the smallest positive integer', () => {
    const ix = new PrefixIndex();
    ix.add('one', 1);
    expect(ix.weight('one')).toBe(1);
  });

  it('add throws RangeError when weight is 0', () => {
    const ix = new PrefixIndex();
    expect(() => ix.add('zero', 0)).toThrow(RangeError);
    expect(ix.size()).toBe(0);
  });

  it('add throws RangeError when weight is negative', () => {
    const ix = new PrefixIndex();
    expect(() => ix.add('neg', -1)).toThrow(RangeError);
    expect(ix.weight('neg')).toBe(0);
  });

  it('add throws RangeError when weight is not an integer', () => {
    const ix = new PrefixIndex();
    expect(() => ix.add('frac', 1.5)).toThrow(RangeError);
    expect(ix.weight('frac')).toBe(0);
  });

  it('add throws RangeError when the word is empty', () => {
    const ix = new PrefixIndex();
    expect(() => ix.add('', 1)).toThrow(RangeError);
    expect(ix.size()).toBe(0);
  });

  it('a whitespace-only word such as a single space is accepted by add and counted by size', () => {
    const ix = new PrefixIndex();
    ix.add(' ', 1);
    expect(ix.size()).toBe(1);
    expect(ix.weight(' ')).toBe(1);
  });

  it('remove deletes a word matched case-insensitively and returns true', () => {
    const ix = new PrefixIndex();
    ix.add('Apple', 2);
    expect(ix.remove('APPLE')).toBe(true);
    expect(ix.weight('apple')).toBe(0);
    expect(ix.size()).toBe(0);
  });

  it('remove returns false for a word that is not stored', () => {
    const ix = new PrefixIndex();
    ix.add('apple', 2);
    expect(ix.remove('pear')).toBe(false);
    expect(ix.size()).toBe(1);
  });

  it('weight returns the current weight case-insensitively and 0 for an absent word', () => {
    const ix = new PrefixIndex();
    ix.add('Tree', 7);
    expect(ix.weight('TREE')).toBe(7);
    expect(ix.weight('forest')).toBe(0);
  });

  it('size returns the number of distinct words, not the total weight', () => {
    const ix = new PrefixIndex();
    ix.add('a', 10); ix.add('b', 20); ix.add('a', 5);
    expect(ix.size()).toBe(2);
  });

  it('complete returns up to k words starting with the prefix, matched case-insensitively', () => {
    const ix = new PrefixIndex();
    ix.add('Alpha', 1); ix.add('alps', 2); ix.add('beta', 3);
    expect(ix.complete('AL', 5)).toEqual(['alps', 'alpha']);
  });

  it('complete returns fewer than k words when fewer match', () => {
    const ix = new PrefixIndex();
    ix.add('one', 1); ix.add('two', 2);
    expect(ix.complete('o', 10)).toEqual(['one']);
  });

  it('complete returns exactly k words when more than k match', () => {
    const ix = new PrefixIndex();
    ix.add('ax', 1); ix.add('ay', 2); ix.add('az', 3);
    expect(ix.complete('a', 2)).toEqual(['az', 'ay']);
  });

  it('complete returns an empty array when no word starts with the prefix', () => {
    const ix = new PrefixIndex();
    ix.add('dog', 1);
    expect(ix.complete('cat', 5)).toEqual([]);
  });

  it('complete with the empty prefix returns words of every letter', () => {
    const ix = new PrefixIndex();
    ix.add('zebra', 1); ix.add('apple', 2); ix.add('Mango', 3);
    expect(ix.complete('', 10)).toEqual(['mango', 'apple', 'zebra']);
  });

  it('complete orders by weight descending, then by plain string order ascending', () => {
    const ix = new PrefixIndex();
    ix.add('bee', 2); ix.add('ant', 2); ix.add('cow', 5);
    expect(ix.complete('', 3)).toEqual(['cow', 'ant', 'bee']);
  });

  it('equal-weight words are ordered by plain < order, where a shorter prefix word comes first', () => {
    const ix = new PrefixIndex();
    ix.add('b-', 1); ix.add('b', 1);
    expect(ix.complete('b', 2)).toEqual(['b', 'b-']);
  });

  it('complete returns an empty array when k is 0', () => {
    const ix = new PrefixIndex();
    ix.add('x', 1);
    expect(ix.complete('', 0)).toEqual([]);
  });

  it('complete returns an empty array when k is negative', () => {
    const ix = new PrefixIndex();
    ix.add('x', 1);
    expect(ix.complete('', -3)).toEqual([]);
  });

  it('countPrefix returns how many stored words start with the prefix', () => {
    const ix = new PrefixIndex();
    ix.add('car', 1); ix.add('cart', 1); ix.add('dog', 1);
    expect(ix.countPrefix('ca')).toBe(2);
    expect(ix.countPrefix('zz')).toBe(0);
  });

  it('countPrefix with the empty prefix returns the number of all stored words', () => {
    const ix = new PrefixIndex();
    ix.add('a', 1); ix.add('b', 1); ix.add('c', 1);
    expect(ix.countPrefix('')).toBe(3);
  });

  it('countPrefix matches the prefix case-insensitively, as complete does', () => {
    const ix = new PrefixIndex();
    ix.add('car', 1); ix.add('cart', 1); ix.add('dog', 1);
    expect(ix.countPrefix('CAR')).toBe(2);
    expect(ix.countPrefix('Ca')).toBe(2);
  });

  it('decay multiplies each weight by the factor and rounds down', () => {
    const ix = new PrefixIndex();
    ix.add('a', 5); ix.add('b', 9); ix.add('c', 10);
    ix.decay(0.5);
    expect(ix.weight('a')).toBe(2);
    expect(ix.weight('b')).toBe(4);
    expect(ix.weight('c')).toBe(5);
  });

  it('decay removes every word whose weight becomes 0', () => {
    const ix = new PrefixIndex();
    ix.add('small', 1); ix.add('big', 8);
    ix.decay(0.5);
    expect(ix.weight('small')).toBe(0);
    expect(ix.remove('small')).toBe(false);
    expect(ix.size()).toBe(1);
    expect(ix.weight('big')).toBe(4);
  });

  it('decay throws RangeError for a factor of 0', () => {
    const ix = new PrefixIndex();
    ix.add('a', 4);
    expect(() => ix.decay(0)).toThrow(RangeError);
    expect(ix.weight('a')).toBe(4);
  });

  it('decay throws RangeError for a factor of 1', () => {
    const ix = new PrefixIndex();
    ix.add('a', 4);
    expect(() => ix.decay(1)).toThrow(RangeError);
    expect(ix.weight('a')).toBe(4);
  });

  it('decay throws RangeError for a negative factor', () => {
    const ix = new PrefixIndex();
    ix.add('a', 4);
    expect(() => ix.decay(-0.5)).toThrow(RangeError);
  });

  it('decay throws RangeError for a factor above 1', () => {
    const ix = new PrefixIndex();
    ix.add('a', 4);
    expect(() => ix.decay(1.5)).toThrow(RangeError);
  });

  it('decay accepts a factor of 0.5', () => {
    const ix = new PrefixIndex();
    ix.add('a', 4);
    expect(() => ix.decay(0.5)).not.toThrow();
    expect(ix.weight('a')).toBe(2);
  });

  it('an index holding 50000 words still returns correct complete, countPrefix and size results', () => {
    const ix = new PrefixIndex();
    for (let i = 0; i < 50000; i++) {
      ix.add('w' + i, (i % 100) + 1);
    }
    expect(ix.size()).toBe(50000);
    expect(ix.countPrefix('w1')).toBe(11111);
    expect(ix.complete('w', 2)).toEqual(['w10099', 'w10199']);
  });
});
