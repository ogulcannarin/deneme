export class RefError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'RefError';
  }
}

export function parseRef(ref: string): { col: number; row: number } {
  const m = /^([A-Z]+)([1-9][0-9]*)$/.exec(ref);
  if (m === null) {
    throw new RefError('bad reference: ' + ref);
  }
  let col = 0;
  for (const ch of m[1]) {
    col = col * 26 + (ch.charCodeAt(0) - 64);
  }
  return { col: col - 1, row: Number(m[2]) - 1 };
}

export function formatRef(col: number, row: number): string {
  if (!Number.isInteger(col) || col < 0) {
    throw new RefError('bad column: ' + String(col));
  }
  if (!Number.isInteger(row) || row < 0) {
    throw new RefError('bad row: ' + String(row));
  }
  let n = col + 1;
  let letters = '';
  while (n > 0) {
    const r = (n - 1) % 26;
    letters = String.fromCharCode(65 + r) + letters;
    n = Math.floor((n - 1) / 26);
  }
  return letters + String(row + 1);
}

export function expandRange(range: string): string[] {
  const m = /^([A-Z]+[0-9]+):([A-Z]+[0-9]+)$/.exec(range);
  if (m === null) {
    throw new RefError('bad range: ' + range);
  }
  const a = parseRef(m[1]);
  const b = parseRef(m[2]);
  const c0 = Math.min(a.col, b.col);
  const c1 = Math.max(a.col, b.col);
  const r0 = Math.min(a.row, b.row);
  const r1 = Math.max(a.row, b.row);
  const out: string[] = [];
  for (let r = r0; r <= r1; r++) {
    for (let c = c0; c <= c1; c++) {
      out.push(formatRef(c, r));
    }
  }
  return out;
}
