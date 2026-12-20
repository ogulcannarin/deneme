import { describe, it, expect } from 'vitest';
import { Deck } from './flashcards';

// Deterministic random source: 1000 evenly spaced values in [0, 1), cycling.
function makeSweep(): () => number {
  let k = 0;
  return () => {
    const u = ((k % 1000) + 0.5) / 1000;
    k++;
    return u;
  };
}

function countDraws(deck: Deck, id: number, draws: number): number {
  let count = 0;
  for (let i = 0; i < draws; i++) {
    if (deck.nextCard().id === id) count++;
  }
  return count;
}

describe('kart destesi', () => {
  it('addCard her kart için sayısal bir id döndürür ve iki kartın id leri farklıdır', () => {
    const deck = new Deck(makeSweep());
    const a = deck.addCard('casa', 'ev');
    const b = deck.addCard('perro', 'köpek');
    expect(typeof a).toBe('number');
    expect(typeof b).toBe('number');
    expect(a).not.toBe(b);
  });

  it('nextCard, eklenen kartın id, front ve back alanlarını içeren bir nesne döndürür', () => {
    const deck = new Deck(makeSweep());
    const id = deck.addCard('casa', 'ev');
    const card = deck.nextCard();
    expect(card.id).toBe(id);
    expect(card.front).toBe('casa');
    expect(card.back).toBe('ev');
  });

  it('Rastgele kaynak verilmeden oluşturulan destede tek kart varken nextCard o kartı döndürür', () => {
    const deck = new Deck();
    const id = deck.addCard('gato', 'kedi');
    const card = deck.nextCard();
    expect(card.id).toBe(id);
    expect(card.front).toBe('gato');
    expect(card.back).toBe('kedi');
  });

  it('nextCard her seferinde eklenmiş kartlardan birini döndürür', () => {
    const deck = new Deck(makeSweep());
    const a = deck.addCard('casa', 'ev');
    const b = deck.addCard('perro', 'köpek');
    const ids = new Set<number>([a, b]);
    for (let i = 0; i < 20; i++) {
      const card = deck.nextCard();
      expect(ids.has(card.id)).toBe(true);
    }
  });

  it('Kartlar birer birer sorulur: 1000 soruda eklenen her kart en az bir kez çıkar', () => {
    const deck = new Deck(makeSweep());
    const a = deck.addCard('casa', 'ev');
    const b = deck.addCard('perro', 'köpek');
    const c = deck.addCard('gato', 'kedi');
    const seen = new Set<number>();
    for (let i = 0; i < 1000; i++) {
      seen.add(deck.nextCard().id);
    }
    expect(seen.has(a)).toBe(true);
    expect(seen.has(b)).toBe(true);
    expect(seen.has(c)).toBe(true);
  });

  it('Bilinmediği işaretlenen kart, işaretlenmeden önceki sıklığından daha sık sorulur', () => {
    const plain = new Deck(makeSweep());
    const a1 = plain.addCard('casa', 'ev');
    plain.addCard('perro', 'köpek');
    const countBefore = countDraws(plain, a1, 1000);

    const marked = new Deck(makeSweep());
    const a2 = marked.addCard('casa', 'ev');
    marked.addCard('perro', 'köpek');
    marked.record(a2, false);
    const countAfter = countDraws(marked, a2, 1000);

    expect(countBefore).toBeGreaterThan(0);
    expect(countAfter).toBeGreaterThan(countBefore);
  });

  it('Bilinmediği işaretlenen kart, işaretlenmeden sonraki ilk iki soruda tekrar sorulur', () => {
    const sources: Array<() => number> = [() => 0, () => 0.999, makeSweep()];
    for (const random of sources) {
      const deck = new Deck(random);
      deck.addCard('casa', 'ev');
      deck.addCard('perro', 'köpek');
      const c = deck.addCard('gato', 'kedi');
      deck.record(c, false);
      const first = deck.nextCard().id;
      const second = deck.nextCard().id;
      expect([first, second]).toContain(c);
    }
  });

  it('Bilinmediği işaretlenen kart, diğer kartlardan daha sık sorulur', () => {
    const deck = new Deck(makeSweep());
    const a = deck.addCard('casa', 'ev');
    const b = deck.addCard('perro', 'köpek');
    deck.record(a, false);
    const countA = countDraws(deck, a, 1000);
    const countB = countDraws(deck, b, 1000);
    expect(countA).toBeGreaterThan(countB);
  });
});
