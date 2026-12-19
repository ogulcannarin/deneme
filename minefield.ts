export type Status = 'playing' | 'won' | 'lost';

function isSize(v: number): boolean {
  return Number.isInteger(v) && v >= 1;
}

export class Minefield {
  private readonly w: number;
  private readonly h: number;
  private readonly mine: boolean[];
  private readonly count: number[];
  private readonly opened: boolean[];
  private readonly flagged: boolean[];
  private readonly mineTotal: number;
  private state: Status = 'playing';

  constructor(width: number, height: number, mines: [number, number][]) {
    if (!isSize(width) || !isSize(height)) {
      throw new RangeError('board size must be integers >= 1');
    }
    this.w = width;
    this.h = height;
    const n = width * height;
    this.mine = new Array<boolean>(n).fill(false);
    this.opened = new Array<boolean>(n).fill(false);
    this.flagged = new Array<boolean>(n).fill(false);
    this.count = new Array<number>(n).fill(0);

    for (const [mx, my] of mines) {
      if (!this.inside(mx, my)) {
        throw new RangeError('mine outside the board');
      }
      const i = this.idx(mx, my);
      if (this.mine[i]) {
        throw new RangeError('duplicate mine');
      }
      this.mine[i] = true;
    }
    if (mines.length >= n) {
      throw new RangeError('no safe cell on the board');
    }
    this.mineTotal = mines.length;

    for (let y = 0; y < height; y++) {
      for (let x = 0; x < width; x++) {
        let c = 0;
        for (const k of this.neighbors(x, y)) {
          if (this.mine[k]) c++;
        }
        this.count[this.idx(x, y)] = c;
      }
    }
  }

  open(x: number, y: number): Status {
    this.checkPos(x, y);
    if (this.state !== 'playing') return this.state;
    const i = this.idx(x, y);
    if (this.opened[i] || this.flagged[i]) return this.state;
    this.reveal(i);
    this.checkWin();
    return this.state;
  }

  toggleFlag(x: number, y: number): boolean {
    this.checkPos(x, y);
    const i = this.idx(x, y);
    if (this.state !== 'playing' || this.opened[i]) {
      return this.flagged[i];
    }
    this.flagged[i] = !this.flagged[i];
    return this.flagged[i];
  }

  openAround(x: number, y: number): Status {
    this.checkPos(x, y);
    if (this.state !== 'playing') return this.state;
    const i = this.idx(x, y);
    if (!this.opened[i] || this.count[i] === 0) return this.state;
    const nb = this.neighbors(x, y);
    let f = 0;
    for (const k of nb) {
      if (this.flagged[k]) f++;
    }
    if (f !== this.count[i]) return this.state;
    for (const k of nb) {
      if (!this.opened[k] && !this.flagged[k]) {
        this.reveal(k);
      }
    }
    this.checkWin();
    return this.state;
  }

  status(): Status {
    return this.state;
  }

  minesLeft(): number {
    let f = 0;
    for (const v of this.flagged) {
      if (v) f++;
    }
    return this.mineTotal - f;
  }

  view(): string[] {
    const rows: string[] = [];
    for (let y = 0; y < this.h; y++) {
      let row = '';
      for (let x = 0; x < this.w; x++) {
        const i = this.idx(x, y);
        if (this.flagged[i]) {
          row += 'F';
        } else if (this.opened[i]) {
          row += this.mine[i] ? '*' : String(this.count[i]);
        } else if (this.state === 'lost' && this.mine[i]) {
          row += '*';
        } else {
          row += '#';
        }
      }
      rows.push(row);
    }
    return rows;
  }

  private inside(x: number, y: number): boolean {
    return Number.isInteger(x) && Number.isInteger(y) &&
      x >= 0 && x < this.w && y >= 0 && y < this.h;
  }

  private checkPos(x: number, y: number): void {
    if (!this.inside(x, y)) {
      throw new RangeError('position outside the board');
    }
  }

  private idx(x: number, y: number): number {
    return y * this.w + x;
  }

  private neighbors(x: number, y: number): number[] {
    const out: number[] = [];
    for (let dy = -1; dy <= 1; dy++) {
      for (let dx = -1; dx <= 1; dx++) {
        if (dx === 0 && dy === 0) continue;
        const nx = x + dx;
        const ny = y + dy;
        if (this.inside(nx, ny)) {
          out.push(this.idx(nx, ny));
        }
      }
    }
    return out;
  }

  // Opens a cell without checking the game status (used by open and openAround).
  private reveal(start: number): void {
    if (this.opened[start] || this.flagged[start]) return;
    if (this.mine[start]) {
      this.opened[start] = true;
      this.state = 'lost';
      return;
    }
    this.opened[start] = true;
    const stack: number[] = [start];
    while (stack.length > 0) {
      const c = stack.pop() as number;
      if (this.count[c] !== 0) continue;
      const cx = c % this.w;
      const cy = Math.floor(c / this.w);
      for (const k of this.neighbors(cx, cy)) {
        if (!this.opened[k] && !this.flagged[k] && !this.mine[k]) {
          this.opened[k] = true;
          stack.push(k);
        }
      }
    }
  }

  private checkWin(): void {
    if (this.state !== 'playing') return;
    for (let i = 0; i < this.mine.length; i++) {
      if (!this.mine[i] && !this.opened[i]) return;
    }
    this.state = 'won';
  }
}
