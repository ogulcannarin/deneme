export interface Slot {
  number: number;
  direction: 'across' | 'down';
  row: number;
  col: number;
  length: number;
  pattern: string;
}

type Cell = [number, number];

const GRID_ROW = /^[#.A-Z]+$/;
const LETTERS = /^[A-Z]+$/;

/** Shared validator used by every entry point. Returns the grid width. */
function validateGrid(rows: string[]): number {
  if (!Array.isArray(rows) || rows.length === 0) {
    throw new RangeError('grid must have at least one row');
  }
  const first = rows[0];
  const width = typeof first === 'string' ? first.length : 0;
  if (width === 0) {
    throw new RangeError('grid rows must not be empty');
  }
  for (const row of rows) {
    if (typeof row !== 'string' || row.length !== width || !GRID_ROW.test(row)) {
      throw new RangeError('invalid grid row');
    }
  }
  return width;
}

function isBlack(rows: string[], r: number, c: number): boolean {
  return rows[r][c] === '#';
}

function startsAcross(rows: string[], r: number, c: number, width: number): boolean {
  if (isBlack(rows, r, c)) return false;
  if (c > 0 && !isBlack(rows, r, c - 1)) return false;
  return c + 1 < width && !isBlack(rows, r, c + 1);
}

function startsDown(rows: string[], r: number, c: number, height: number): boolean {
  if (isBlack(rows, r, c)) return false;
  if (r > 0 && !isBlack(rows, r - 1, c)) return false;
  return r + 1 < height && !isBlack(rows, r + 1, c);
}

function runLengthAcross(rows: string[], r: number, c: number, width: number): number {
  let e = c;
  while (e < width && !isBlack(rows, r, e)) e++;
  return e - c;
}

function runLengthDown(rows: string[], r: number, c: number, height: number): number {
  let e = r;
  while (e < height && !isBlack(rows, e, c)) e++;
  return e - r;
}

function computeSlots(rows: string[]): Slot[] {
  const width = validateGrid(rows);
  const height = rows.length;
  const numbers: number[][] = rows.map(() => new Array<number>(width).fill(0));
  const acrossStart: boolean[][] = rows.map(() => new Array<boolean>(width).fill(false));
  const downStart: boolean[][] = rows.map(() => new Array<boolean>(width).fill(false));
  let counter = 0;
  for (let r = 0; r < height; r++) {
    for (let c = 0; c < width; c++) {
      const a = startsAcross(rows, r, c, width) && runLengthAcross(rows, r, c, width) >= 2;
      const d = startsDown(rows, r, c, height) && runLengthDown(rows, r, c, height) >= 2;
      acrossStart[r][c] = a;
      downStart[r][c] = d;
      if (a || d) {
        counter++;
        numbers[r][c] = counter;
      }
    }
  }
  const slots: Slot[] = [];
  for (let r = 0; r < height; r++) {
    for (let c = 0; c < width; c++) {
      if (acrossStart[r][c]) {
        const len = runLengthAcross(rows, r, c, width);
        slots.push({
          number: numbers[r][c],
          direction: 'across',
          row: r,
          col: c,
          length: len,
          pattern: rows[r].slice(c, c + len),
        });
      }
    }
  }
  for (let r = 0; r < height; r++) {
    for (let c = 0; c < width; c++) {
      if (downStart[r][c]) {
        const len = runLengthDown(rows, r, c, height);
        let pattern = '';
        for (let i = 0; i < len; i++) pattern += rows[r + i][c];
        slots.push({
          number: numbers[r][c],
          direction: 'down',
          row: r,
          col: c,
          length: len,
          pattern,
        });
      }
    }
  }
  return slots;
}

function slotCells(slot: Slot): Cell[] {
  const cells: Cell[] = [];
  for (let i = 0; i < slot.length; i++) {
    cells.push(slot.direction === 'across'
      ? [slot.row, slot.col + i]
      : [slot.row + i, slot.col]);
  }
  return cells;
}

export function findSlots(rows: string[]): Slot[] {
  return computeSlots(rows);
}

export function placeWord(
  rows: string[],
  number: number,
  direction: 'across' | 'down',
  word: string,
): string[] {
  validateGrid(rows);
  if (typeof word !== 'string' || !LETTERS.test(word)) {
    throw new RangeError('word must contain only A-Z');
  }
  const slots = computeSlots(rows);
  const slot = slots.find((s) => s.number === number && s.direction === direction);
  if (slot === undefined) {
    throw new RangeError('no such slot');
  }
  if (word.length !== slot.length) {
    throw new RangeError('word length does not match slot');
  }
  const grid = rows.map((r) => r.split(''));
  const cells = slotCells(slot);
  for (let i = 0; i < cells.length; i++) {
    const [r, c] = cells[i];
    const current = grid[r][c];
    if (current !== '.' && current !== word[i]) {
      throw new RangeError('word conflicts with existing letter');
    }
    grid[r][c] = word[i];
  }
  return grid.map((r) => r.join(''));
}

export function solve(rows: string[], words: string[]): string[] | null {
  validateGrid(rows);
  if (!Array.isArray(words)) {
    throw new RangeError('words must be an array');
  }
  for (const w of words) {
    if (typeof w !== 'string' || !LETTERS.test(w)) {
      throw new RangeError('word must contain only A-Z');
    }
  }
  const slots = computeSlots(rows);
  const grid = rows.map((r) => r.split(''));
  const cellsOf = slots.map(slotCells);
  const used: boolean[] = words.map(() => false);
  const done: boolean[] = slots.map(() => false);

  const fits = (k: number, word: string): boolean => {
    const cells = cellsOf[k];
    if (word.length !== cells.length) return false;
    for (let i = 0; i < cells.length; i++) {
      const [r, c] = cells[i];
      const ch = grid[r][c];
      if (ch !== '.' && ch !== word[i]) return false;
    }
    return true;
  };

  const candidates = (k: number): number[] => {
    const out: number[] = [];
    for (let j = 0; j < words.length; j++) {
      if (!used[j] && fits(k, words[j])) out.push(j);
    }
    return out;
  };

  const search = (remaining: number): boolean => {
    if (remaining === 0) return true;
    let best = -1;
    let bestList: number[] = [];
    for (let k = 0; k < slots.length; k++) {
      if (done[k]) continue;
      const list = candidates(k);
      if (list.length === 0) return false;
      if (best < 0 || list.length < bestList.length) {
        best = k;
        bestList = list;
      }
    }
    done[best] = true;
    const cells = cellsOf[best];
    for (const j of bestList) {
      used[j] = true;
      const written: Cell[] = [];
      const word = words[j];
      for (let i = 0; i < cells.length; i++) {
        const [r, c] = cells[i];
        if (grid[r][c] === '.') {
          grid[r][c] = word[i];
          written.push([r, c]);
        }
      }
      if (search(remaining - 1)) return true;
      for (const [r, c] of written) grid[r][c] = '.';
      used[j] = false;
    }
    done[best] = false;
    return false;
  };

  if (!search(slots.length)) return null;
  return grid.map((r) => r.join(''));
}
