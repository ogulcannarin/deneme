export type Card = { id: number; front: string; back: string };

interface Entry {
  card: Card;
  weight: number;
  asked: number;
  // Number of questions left before a missed card must reappear; null when not pending.
  pending: number | null;
}

const MAX_WEIGHT = 1024;
const REPEAT_WITHIN = 2;

export class Deck {
  private entries: Entry[] = [];
  private nextId: number = 1;
  private readonly random: () => number;

  constructor(random?: () => number) {
    this.random = random ?? Math.random;
  }

  addCard(front: string, back: string): number {
    const id = this.nextId;
    this.nextId += 1;
    this.entries.push({
      card: { id, front, back },
      weight: 1,
      asked: 0,
      pending: null,
    });
    return id;
  }

  nextCard(): Card {
    if (this.entries.length === 0) {
      throw new RangeError("deck is empty");
    }

    for (const e of this.entries) {
      if (e.pending !== null) {
        e.pending -= 1;
      }
    }

    let chosen: Entry | undefined = this.entries.find(
      (e) => e.pending !== null && e.pending <= 0,
    );
    if (chosen !== undefined) {
      chosen.pending = null;
    } else {
      // Every card is asked at least once before weighted repetition starts.
      chosen = this.entries.find((e) => e.asked === 0);
    }
    if (chosen === undefined) {
      chosen = this.weightedPick();
    }

    chosen.asked += 1;
    return { id: chosen.card.id, front: chosen.card.front, back: chosen.card.back };
  }

  record(id: number, remembered: boolean): void {
    const entry = this.entries.find((e) => e.card.id === id);
    if (entry === undefined) {
      throw new RangeError(`unknown card id: ${id}`);
    }
    if (remembered) {
      entry.weight = 1;
      entry.pending = null;
    } else {
      entry.weight = Math.min(entry.weight * 2, MAX_WEIGHT);
      entry.pending = REPEAT_WITHIN;
    }
  }

  private weightedPick(): Entry {
    let total = 0;
    for (const e of this.entries) {
      total += e.weight;
    }
    let r = this.random() * total;
    for (const e of this.entries) {
      if (r < e.weight) {
        return e;
      }
      r -= e.weight;
    }
    return this.entries[this.entries.length - 1];
  }
}
