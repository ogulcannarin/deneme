export class CardError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'CardError';
  }
}

export interface Card {
  rank: number;
  suit: 'c' | 'd' | 'h' | 's';
}

const RANK_SYMBOLS = '23456789TJQKA';
const CARD_TOKEN = /^[2-9TJQKA][cdhs]$/;

export function parseCards(text: string): Card[] {
  const trimmed = text.trim();
  if (trimmed === '') {
    return [];
  }
  const tokens = trimmed.split(/\s+/);
  const seen = new Set<string>();
  const cards: Card[] = [];
  for (const token of tokens) {
    if (!CARD_TOKEN.test(token)) {
      throw new CardError(`unreadable card: ${token}`);
    }
    if (seen.has(token)) {
      throw new CardError(`card repeated: ${token}`);
    }
    seen.add(token);
    const rank = RANK_SYMBOLS.indexOf(token[0]) + 2;
    const suit = token[1] as Card['suit'];
    cards.push({ rank, suit });
  }
  return cards;
}

export function formatCard(card: Card): string {
  if (!Number.isInteger(card.rank) || card.rank < 2 || card.rank > 14) {
    throw new CardError(`invalid rank: ${card.rank}`);
  }
  return RANK_SYMBOLS[card.rank - 2] + card.suit;
}
