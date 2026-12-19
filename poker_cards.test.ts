import { describe, it, expect } from 'vitest';
import { CardError, Card, parseCards, formatCard } from './poker_cards';
import { rankFive, bestHand, compareRanks, winners } from './poker_rank';

const cs = (t: string): Card[] => parseCards(t);
const five = (t: string) => rankFive(parseCards(t));
const best = (t: string) => bestHand(parseCards(t));

describe('parseCards and formatCard', () => {
  it('parses each card token into rank and suit, keeping input order', () => {
    expect(parseCards('As Td 9h 2c')).toEqual([
      { rank: 14, suit: 's' },
      { rank: 10, suit: 'd' },
      { rank: 9, suit: 'h' },
      { rank: 2, suit: 'c' },
    ]);
  });

  it('maps T J Q K A to ranks 10 11 12 13 14', () => {
    expect(parseCards('Tc Jc Qc Kc Ac').map(c => c.rank)).toEqual([10, 11, 12, 13, 14]);
  });

  it('maps numeric ranks 2 to 9 to themselves', () => {
    expect(parseCards('2c 3c 4c 5c 6c 7c 8c 9c').map(c => c.rank)).toEqual([2, 3, 4, 5, 6, 7, 8, 9]);
  });

  it('empty text gives an empty array', () => {
    expect(parseCards('')).toEqual([]);
  });

  it('text containing only spaces gives an empty array', () => {
    expect(parseCards('   ')).toEqual([]);
  });

  it('an unreadable card token throws CardError', () => {
    for (const t of ['Xs', '1c', 'AS', 'A', 'Ahh', 'Ta']) {
      expect(() => parseCards(t)).toThrow(CardError);
    }
  });

  it('a card repeated in the text throws CardError', () => {
    expect(() => parseCards('Ah 2c Ah')).toThrow(CardError);
  });

  it('the same rank with another suit is not a repeated card', () => {
    expect(parseCards('Ah As').length).toBe(2);
  });

  it('CardError is an Error subclass', () => {
    const e = new CardError('bad');
    expect(e).toBeInstanceOf(Error);
    expect(e).toBeInstanceOf(CardError);
  });

  it('formatCard returns rank symbol then suit letter, e.g. As, Td, 9h, 2c', () => {
    expect(formatCard({ rank: 14, suit: 's' })).toBe('As');
    expect(formatCard({ rank: 10, suit: 'd' })).toBe('Td');
    expect(formatCard({ rank: 9, suit: 'h' })).toBe('9h');
    expect(formatCard({ rank: 2, suit: 'c' })).toBe('2c');
  });

  it('formatCard maps ranks 11 12 13 to J Q K', () => {
    expect(formatCard({ rank: 11, suit: 'd' })).toBe('Jd');
    expect(formatCard({ rank: 12, suit: 's' })).toBe('Qs');
    expect(formatCard({ rank: 13, suit: 'c' })).toBe('Kc');
  });

  it('formatCard output read back with parseCards gives the same cards', () => {
    const text = 'As Td 9h 2c Kd';
    expect(parseCards(text).map(formatCard).join(' ')).toBe(text);
  });
});

describe('rankFive', () => {
  it('ranks a high card hand as category 0 high card with descending kickers', () => {
    expect(five('2c 5d 9h Jc Ks')).toEqual({ category: 0, name: 'high card', kickers: [13, 11, 9, 5, 2] });
  });

  it('ranks a pair as category 1 with the pair rank first in kickers', () => {
    expect(five('Kc Kd 7h 4s 2c')).toEqual({ category: 1, name: 'pair', kickers: [13, 13, 7, 4, 2] });
  });

  it('ranks two pair as category 2; K K 7 7 2 gives kickers 13 13 7 7 2', () => {
    expect(five('Kc Kd 7h 7s 2c')).toEqual({ category: 2, name: 'two pair', kickers: [13, 13, 7, 7, 2] });
  });

  it('ranks three of a kind as category 3 with the trips first in kickers', () => {
    expect(five('Kc Kd Ks 7h 2c')).toEqual({ category: 3, name: 'three of a kind', kickers: [13, 13, 13, 7, 2] });
  });

  it('ranks a straight as category 4 with descending kickers', () => {
    expect(five('5c 6d 7h 8s 9c')).toEqual({ category: 4, name: 'straight', kickers: [9, 8, 7, 6, 5] });
  });

  it('ranks the wheel A 2 3 4 5 as a straight with kickers 5 4 3 2 1', () => {
    expect(five('Ac 2d 3h 4s 5c')).toEqual({ category: 4, name: 'straight', kickers: [5, 4, 3, 2, 1] });
  });

  it('ranks T J Q K A as a straight with kickers 14 13 12 11 10', () => {
    expect(five('Tc Jd Qh Ks Ac')).toEqual({ category: 4, name: 'straight', kickers: [14, 13, 12, 11, 10] });
  });

  it('ranks a flush as category 5 even when the ranks are not a straight', () => {
    expect(five('Ah 2h 3h 4h 6h')).toEqual({ category: 5, name: 'flush', kickers: [14, 6, 4, 3, 2] });
    expect(five('2h 5h 9h Jh Kh')).toEqual({ category: 5, name: 'flush', kickers: [13, 11, 9, 5, 2] });
  });

  it('ranks a full house as category 6 with the trips first in kickers', () => {
    expect(five('Kc Kd Ks 7h 7c')).toEqual({ category: 6, name: 'full house', kickers: [13, 13, 13, 7, 7] });
  });

  it('ranks four of a kind as category 7 with the kicker last', () => {
    expect(five('Kc Kd Ks Kh 2c')).toEqual({ category: 7, name: 'four of a kind', kickers: [13, 13, 13, 13, 2] });
  });

  it('ranks a straight flush as category 8', () => {
    expect(five('5h 6h 7h 8h 9h')).toEqual({ category: 8, name: 'straight flush', kickers: [9, 8, 7, 6, 5] });
  });

  it('ranks the wheel straight flush A 2 3 4 5 of one suit with kickers 5 4 3 2 1', () => {
    expect(five('Ah 2h 3h 4h 5h')).toEqual({ category: 8, name: 'straight flush', kickers: [5, 4, 3, 2, 1] });
  });

  it('ranks an ace-high hand that is not a straight as high card with kicker 14 first', () => {
    expect(five('Ac Kd Qh Js 9c')).toEqual({ category: 0, name: 'high card', kickers: [14, 13, 12, 11, 9] });
  });

  it('category names are exactly high card, pair, two pair, three of a kind, straight, flush, full house, four of a kind, straight flush for categories 0 to 8', () => {
    const samples = ['2c 5d 9h Jc Ks', 'Kc Kd 7h 4s 2c', 'Kc Kd 7h 7s 2c', 'Kc Kd Ks 7h 2c', '5c 6d 7h 8s 9c', 'Ah 2h 3h 4h 6h', 'Kc Kd Ks 7h 7c', 'Kc Kd Ks Kh 2c', '5h 6h 7h 8h 9h'];
    expect(samples.map(t => five(t).name)).toEqual(['high card', 'pair', 'two pair', 'three of a kind', 'straight', 'flush', 'full house', 'four of a kind', 'straight flush']);
    expect(samples.map(t => five(t).category)).toEqual([0, 1, 2, 3, 4, 5, 6, 7, 8]);
  });

  it('rankFive throws CardError for 4, 6 or 0 cards', () => {
    expect(() => rankFive(cs('2c 3d 4h 5s'))).toThrow(CardError);
    expect(() => rankFive(cs('2c 3d 4h 5s 6c 7d'))).toThrow(CardError);
    expect(() => rankFive([])).toThrow(CardError);
  });
});

describe('bestHand', () => {
  it('bestHand of five cards equals rankFive of the same cards', () => {
    expect(best('Kc Kd 7h 7s 2c')).toEqual(five('Kc Kd 7h 7s 2c'));
  });

  it('bestHand of seven cards finds the royal straight flush among them', () => {
    expect(best('Ah Kh Qh Jh Th 2c 3d')).toEqual({ category: 8, name: 'straight flush', kickers: [14, 13, 12, 11, 10] });
  });

  it('bestHand of seven cards chooses the pair and its best three kickers', () => {
    expect(best('2c 2d 5h 7s 9c Jd Kh')).toEqual({ category: 1, name: 'pair', kickers: [2, 2, 13, 11, 9] });
  });

  it('bestHand of seven cards chooses two pair with the best fifth card', () => {
    expect(best('Kc Kd 7h 7s 2c 3d 4h')).toEqual({ category: 2, name: 'two pair', kickers: [13, 13, 7, 7, 4] });
  });

  it('bestHand accepts six cards', () => {
    expect(best('Kc Kd 7h 7s 2c 3d')).toEqual({ category: 2, name: 'two pair', kickers: [13, 13, 7, 7, 3] });
  });

  it('bestHand chooses a straight over a pair among seven cards', () => {
    expect(best('5c 6d 7h 8s 9c Kd Kh')).toEqual({ category: 4, name: 'straight', kickers: [9, 8, 7, 6, 5] });
  });

  it('bestHand throws CardError for 4 or 8 cards', () => {
    expect(() => bestHand(cs('2c 3d 4h 5s'))).toThrow(CardError);
    expect(() => bestHand(cs('2c 3c 4c 5c 6c 7c 8c 9c'))).toThrow(CardError);
  });
});

describe('compareRanks', () => {
  it('compareRanks is positive when the first hand is a pair and the second a high card, negative the reverse', () => {
    const pair = five('Kc Kd 7h 4s 2c');
    const high = five('Ah Qd 9c 5s 3d');
    expect(compareRanks(pair, high)).toBeGreaterThan(0);
    expect(compareRanks(high, pair)).toBeLessThan(0);
  });

  it('compareRanks with equal pairs compares the kickers in order and a higher kicker wins', () => {
    const lowKicker = five('Kc Kd 7h 4s 2c');
    const highKicker = five('Kh Kd 7c 4d 3c');
    expect(compareRanks(lowKicker, highKicker)).toBeLessThan(0);
    expect(compareRanks(highKicker, lowKicker)).toBeGreaterThan(0);
  });

  it('compareRanks compares the first kicker before later kickers: pair of aces beats pair of kings with an ace-high side card', () => {
    expect(compareRanks(five('Ac Ad 2h 3s 4c'), five('Kc Kd Ah Qs Jc'))).toBeGreaterThan(0);
  });

  it('compareRanks compares category before kickers: a flush beats a straight', () => {
    const flush = five('2h 5h 9h Jh 3h');
    const straight = five('Ac 2d 3h 4s 5c');
    expect(compareRanks(flush, straight)).toBeGreaterThan(0);
    expect(compareRanks(straight, flush)).toBeLessThan(0);
  });

  it('compareRanks gives 0 for hands equal in rank whatever their suits', () => {
    expect(compareRanks(five('Ks Kd 7h 7c 2s'), five('Kh Kc 7s 7d 2h'))).toBe(0);
    expect(compareRanks(five('Ah 2d 3c 4s 6h'), five('As 2c 3h 4d 6s'))).toBe(0);
  });

  it('compareRanks gives a straight flush above four of a kind', () => {
    expect(compareRanks(five('5h 6h 7h 8h 9h'), five('Kc Kd Ks Kh 2c'))).toBeGreaterThan(0);
  });

  it('compareRanks reverses sign when its arguments are swapped', () => {
    const a = five('Kc Kd Ks 7h 2c');
    const b = five('Qc Qd Qs 7h 2c');
    expect(Math.sign(compareRanks(a, b))).toBe(-Math.sign(compareRanks(b, a)));
    expect(compareRanks(a, b)).not.toBe(0);
  });
});

describe('winners', () => {
  it('winners returns the indices of all tied best hands in ascending order, for the example board', () => {
    expect(winners('Ks Kd 7h 7c 2s', ['Ah 3d', 'Ac 4d', 'Qh Jd'])).toEqual([0, 1]);
  });

  it('winners returns only the single player with the best hand', () => {
    expect(winners('Ts Jd Qh 2c 3d', ['Kh 9c', '2h 4c'])).toEqual([0]);
  });

  it('winners returns ascending indices of tied players, skipping weaker ones', () => {
    expect(winners('Ks Kd 7h 7c 2s', ['Ah 3d', 'Qh Jd', 'Ac 4d'])).toEqual([0, 2]);
  });

  it('winners accepts a board of 3 cards', () => {
    expect(winners('Ks Kd 7h', ['Kc 2d', 'Qh Jd'])).toEqual([0]);
  });

  it('winners with a royal board ties all players, who play the board', () => {
    expect(winners('Ah Kh Qh Jh Th', ['2c 3d', '4s 5c'])).toEqual([0, 1]);
  });

  it('winners counts a flush made with board cards by a player holding one matching card', () => {
    expect(winners('Ah 5h 9h Jh 2c', ['Kh 3d', 'Qc Td'])).toEqual([0]);
  });

  it('winners accepts a single player', () => {
    expect(winners('Ks Kd 7h', ['Ah 3d'])).toEqual([0]);
  });

  it('winners throws CardError for a board of 2 or 6 cards', () => {
    expect(() => winners('Ks Kd', ['Ah 3d'])).toThrow(CardError);
    expect(() => winners('Ks Kd 7h 7c 2s 3c', ['Ah 3d'])).toThrow(CardError);
  });

  it('winners throws CardError when a player does not hold exactly 2 cards', () => {
    expect(() => winners('Ks Kd 7h', ['Ah'])).toThrow(CardError);
    expect(() => winners('Ks Kd 7h', ['Ah 3d 4c'])).toThrow(CardError);
  });

  it('winners throws CardError for zero players', () => {
    expect(() => winners('Ks Kd 7h', [])).toThrow(CardError);
  });

  it('winners throws CardError when a hand repeats a board card', () => {
    expect(() => winners('Ks Kd 7h', ['Ks 3d'])).toThrow(CardError);
  });

  it('winners throws CardError when two players hold the same card', () => {
    expect(() => winners('Ks Kd 7h', ['Ah 3d', 'Ah 4d'])).toThrow(CardError);
  });

  it('winners throws CardError when the board repeats a card', () => {
    expect(() => winners('Ks Ks 7h', ['Ah 3d'])).toThrow(CardError);
  });

  it('winners throws CardError for an unreadable card', () => {
    expect(() => winners('Ks Kd 7h', ['Xh 3d'])).toThrow(CardError);
  });
});
