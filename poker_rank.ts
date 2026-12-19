import { Card, CardError, parseCards, formatCard } from './poker_cards';

export interface HandRank {
  category: number;
  name: string;
  kickers: number[];
}

const NAMES = [
  'high card',
  'pair',
  'two pair',
  'three of a kind',
  'straight',
  'flush',
  'full house',
  'four of a kind',
  'straight flush',
];

export function rankFive(cards: Card[]): HandRank {
  if (cards.length !== 5) {
    throw new CardError('a hand needs exactly 5 cards');
  }
  const counts: number[] = new Array<number>(15).fill(0);
  for (const c of cards) {
    counts[c.rank] += 1;
  }
  const ranked: number[] = [];
  for (let r = 2; r <= 14; r++) {
    if (counts[r] > 0) {
      ranked.push(r);
    }
  }
  ranked.sort((x, y) => counts[y] - counts[x] || y - x);

  const shape = ranked.map((r) => counts[r]).join(',');
  const flush = cards.every((c) => c.suit === cards[0].suit);
  const distinct = ranked.length === 5;
  const wheel =
    distinct && counts[14] === 1 && counts[2] === 1 && counts[3] === 1 && counts[4] === 1 && counts[5] === 1;
  const straight = distinct && (wheel || ranked[0] - ranked[4] === 4);

  let category: number;
  if (straight && flush) {
    category = 8;
  } else if (shape === '4,1') {
    category = 7;
  } else if (shape === '3,2') {
    category = 6;
  } else if (flush) {
    category = 5;
  } else if (straight) {
    category = 4;
  } else if (shape === '3,1,1') {
    category = 3;
  } else if (shape === '2,2,1') {
    category = 2;
  } else if (shape === '2,1,1,1') {
    category = 1;
  } else {
    category = 0;
  }

  let kickers: number[];
  if (wheel) {
    kickers = [5, 4, 3, 2, 1];
  } else {
    kickers = [];
    for (const r of ranked) {
      for (let i = 0; i < counts[r]; i++) {
        kickers.push(r);
      }
    }
  }

  return { category, name: NAMES[category], kickers };
}

export function bestHand(cards: Card[]): HandRank {
  const n = cards.length;
  if (n < 5 || n > 7) {
    throw new CardError('a best hand needs 5 to 7 cards');
  }
  let best: HandRank | null = null;
  for (let a = 0; a < n; a++) {
    for (let b = a + 1; b < n; b++) {
      for (let c = b + 1; c < n; c++) {
        for (let d = c + 1; d < n; d++) {
          for (let e = d + 1; e < n; e++) {
            const r = rankFive([cards[a], cards[b], cards[c], cards[d], cards[e]]);
            if (best === null || compareRanks(r, best) > 0) {
              best = r;
            }
          }
        }
      }
    }
  }
  if (best === null) {
    throw new CardError('no hand');
  }
  return best;
}

export function compareRanks(a: HandRank, b: HandRank): number {
  if (a.category !== b.category) {
    return a.category - b.category;
  }
  const len = Math.max(a.kickers.length, b.kickers.length);
  for (let i = 0; i < len; i++) {
    const x = a.kickers[i] ?? 0;
    const y = b.kickers[i] ?? 0;
    if (x !== y) {
      return x - y;
    }
  }
  return 0;
}

export function winners(board: string, hands: string[]): number[] {
  const boardCards = parseCards(board);
  if (boardCards.length < 3 || boardCards.length > 5) {
    throw new CardError('the board needs 3 to 5 cards');
  }
  if (hands.length === 0) {
    throw new CardError('no players');
  }
  const seen = new Set<string>();
  for (const c of boardCards) {
    const key = formatCard(c);
    if (seen.has(key)) {
      throw new CardError(`card repeated: ${key}`);
    }
    seen.add(key);
  }
  const parsed: Card[][] = [];
  for (const h of hands) {
    const cards = parseCards(h);
    if (cards.length !== 2) {
      throw new CardError('each player needs exactly 2 cards');
    }
    for (const c of cards) {
      const key = formatCard(c);
      if (seen.has(key)) {
        throw new CardError(`card repeated: ${key}`);
      }
      seen.add(key);
    }
    parsed.push(cards);
  }

  const ranks = parsed.map((h) => bestHand([...boardCards, ...h]));
  let best = ranks[0];
  for (const r of ranks) {
    if (compareRanks(r, best) > 0) {
      best = r;
    }
  }
  const result: number[] = [];
  for (let i = 0; i < ranks.length; i++) {
    if (compareRanks(ranks[i], best) === 0) {
      result.push(i);
    }
  }
  return result;
}
