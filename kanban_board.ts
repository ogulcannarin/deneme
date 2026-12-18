export class BoardError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'BoardError';
  }
}

export class WipLimitError extends BoardError {
  constructor(message: string) {
    super(message);
    this.name = 'WipLimitError';
  }
}

interface CardState {
  column: number;
  blocked: string | null;
  history: string[];
}

function isPositiveInt(v: unknown): v is number {
  return typeof v === 'number' && Number.isInteger(v) && v > 0;
}

function isBlankText(v: unknown): boolean {
  return typeof v !== 'string' || v.trim() === '';
}

export class Board {
  private readonly names: string[] = [];
  private readonly limits: (number | null)[] = [];
  private readonly contents: string[][] = [];
  private readonly cards = new Map<string, CardState>();
  private counter = 0;

  constructor(columns: { name: string; wipLimit?: number }[]) {
    if (!Array.isArray(columns) || columns.length === 0) {
      throw new BoardError('at least one column is required');
    }
    const seen = new Set<string>();
    const names: string[] = [];
    const limits: (number | null)[] = [];
    for (const col of columns) {
      if (isBlankText(col.name)) {
        throw new BoardError('column name must be a non-empty string');
      }
      if (seen.has(col.name)) {
        throw new BoardError('duplicate column name: ' + col.name);
      }
      seen.add(col.name);
      let limit: number | null = null;
      if (col.wipLimit !== undefined) {
        if (!isPositiveInt(col.wipLimit)) {
          throw new BoardError('wipLimit must be a positive integer');
        }
        limit = col.wipLimit;
      }
      names.push(col.name);
      limits.push(limit);
    }
    for (let i = 0; i < names.length; i++) {
      this.names.push(names[i]);
      this.limits.push(limits[i]);
      this.contents.push([]);
    }
  }

  addCard(title: string): string {
    if (isBlankText(title)) {
      throw new BoardError('card title must be a non-empty string');
    }
    if (this.isFull(0)) {
      throw new WipLimitError('first column is at its WIP limit');
    }
    this.counter += 1;
    const id = 'C' + String(this.counter);
    this.cards.set(id, {
      column: 0,
      blocked: null,
      history: [this.names[0]],
    });
    this.contents[0].push(id);
    return id;
  }

  move(cardId: string, toColumn: string): void {
    const card = this.requireCard(cardId);
    const target = this.requireColumn(toColumn);
    const from = card.column;
    if (target === from) {
      throw new BoardError('card is already in column ' + toColumn);
    }
    if (Math.abs(target - from) !== 1) {
      throw new BoardError('target column is not adjacent');
    }
    if (card.blocked !== null) {
      throw new BoardError('blocked card cannot be moved');
    }
    if (from === this.names.length - 1) {
      throw new BoardError('card in the last column cannot be moved');
    }
    if (this.isFull(target)) {
      throw new WipLimitError('target column is at its WIP limit');
    }
    const src = this.contents[from];
    src.splice(src.indexOf(cardId), 1);
    this.contents[target].push(cardId);
    card.column = target;
    card.history.push(this.names[target]);
  }

  block(cardId: string, reason: string): void {
    const card = this.requireCard(cardId);
    if (isBlankText(reason)) {
      throw new BoardError('block reason must be a non-empty string');
    }
    if (card.blocked !== null) {
      throw new BoardError('card is already blocked');
    }
    card.blocked = reason;
  }

  unblock(cardId: string): void {
    const card = this.requireCard(cardId);
    if (card.blocked === null) {
      throw new BoardError('card is not blocked');
    }
    card.blocked = null;
  }

  column(name: string): string[] {
    const idx = this.requireColumn(name);
    return this.contents[idx].slice();
  }

  history(cardId: string): string[] {
    const card = this.requireCard(cardId);
    return card.history.slice();
  }

  blocked(): { id: string; reason: string }[] {
    const result: { id: string; reason: string }[] = [];
    for (const [id, card] of this.cards) {
      if (card.blocked !== null) {
        result.push({ id, reason: card.blocked });
      }
    }
    result.sort((a, b) => Number(a.id.slice(1)) - Number(b.id.slice(1)));
    return result;
  }

  setWipLimit(column: string, limit: number | null): void {
    const idx = this.requireColumn(column);
    if (limit !== null && !isPositiveInt(limit)) {
      throw new BoardError('wipLimit must be a positive integer or null');
    }
    if (limit !== null && limit < this.contents[idx].length) {
      throw new WipLimitError('new limit is below the current card count');
    }
    this.limits[idx] = limit;
  }

  private isFull(idx: number): boolean {
    const limit = this.limits[idx];
    return limit !== null && this.contents[idx].length >= limit;
  }

  private requireColumn(name: string): number {
    const idx = this.names.indexOf(name);
    if (idx < 0) {
      throw new BoardError('unknown column: ' + String(name));
    }
    return idx;
  }

  private requireCard(cardId: string): CardState {
    const card = this.cards.get(cardId);
    if (card === undefined) {
      throw new BoardError('unknown card: ' + String(cardId));
    }
    return card;
  }
}
