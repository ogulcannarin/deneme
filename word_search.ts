// Word search over a grid of single-character strings.
// Scans start cells row by row, left to right; from each cell tries all eight
// directions (horizontal, vertical, diagonal, and their reverses) and returns
// the first complete match. Coordinates are 0-based [row, column].

export function findWord(
  grid: string[],
  word: string
): { start: [number, number]; end: [number, number] } | null {
  if (word.length === 0) {
    return null;
  }

  const directions: ReadonlyArray<readonly [number, number]> = [
    [0, 1],
    [1, 0],
    [1, 1],
    [1, -1],
    [0, -1],
    [-1, 0],
    [-1, -1],
    [-1, 1],
  ];

  for (let r = 0; r < grid.length; r++) {
    const startRow = grid[r];
    if (startRow === undefined) {
      continue;
    }
    for (let c = 0; c < startRow.length; c++) {
      if (startRow[c] !== word[0]) {
        continue;
      }
      for (const [dr, dc] of directions) {
        if (matchesAt(grid, word, r, c, dr, dc)) {
          const endR = r + dr * (word.length - 1);
          const endC = c + dc * (word.length - 1);
          return { start: [r, c], end: [endR, endC] };
        }
      }
    }
  }
  return null;
}

function matchesAt(
  grid: string[],
  word: string,
  r: number,
  c: number,
  dr: number,
  dc: number
): boolean {
  for (let k = 0; k < word.length; k++) {
    const rr = r + dr * k;
    const cc = c + dc * k;
    if (rr < 0 || rr >= grid.length) {
      return false;
    }
    const row = grid[rr];
    if (row === undefined || cc < 0 || cc >= row.length) {
      return false;
    }
    if (row[cc] !== word[k]) {
      return false;
    }
  }
  return true;
}
