export class GridError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "GridError";
  }
}

interface ParsedGrid {
  h: number;
  w: number;
  blocked: boolean[];
  cost: number[];
  partner: number[];
  start: number;
  end: number;
}

class MinHeap {
  private keys: number[] = [];
  private vals: number[] = [];

  size(): number {
    return this.keys.length;
  }

  push(key: number, val: number): void {
    this.keys.push(key);
    this.vals.push(val);
    let i = this.keys.length - 1;
    while (i > 0) {
      const p = (i - 1) >> 1;
      if (this.keys[p] <= this.keys[i]) break;
      this.swap(p, i);
      i = p;
    }
  }

  pop(): [number, number] {
    const topKey = this.keys[0];
    const topVal = this.vals[0];
    const lastKey = this.keys.pop() as number;
    const lastVal = this.vals.pop() as number;
    if (this.keys.length > 0) {
      this.keys[0] = lastKey;
      this.vals[0] = lastVal;
      const n = this.keys.length;
      let i = 0;
      for (;;) {
        const l = 2 * i + 1;
        const r = l + 1;
        let m = i;
        if (l < n && this.keys[l] < this.keys[m]) m = l;
        if (r < n && this.keys[r] < this.keys[m]) m = r;
        if (m === i) break;
        this.swap(i, m);
        i = m;
      }
    }
    return [topKey, topVal];
  }

  private swap(a: number, b: number): void {
    const tk = this.keys[a];
    this.keys[a] = this.keys[b];
    this.keys[b] = tk;
    const tv = this.vals[a];
    this.vals[a] = this.vals[b];
    this.vals[b] = tv;
  }
}

function parse(grid: string[]): ParsedGrid {
  if (!Array.isArray(grid) || grid.length === 0) {
    throw new GridError("map is empty");
  }
  const h = grid.length;
  const first = grid[0];
  if (typeof first !== "string") {
    throw new GridError("row is not a string");
  }
  const w = first.length;
  if (w === 0) {
    throw new GridError("map rows are empty");
  }
  for (const row of grid) {
    if (typeof row !== "string" || row.length !== w) {
      throw new GridError("row lengths differ");
    }
  }

  const total = h * w;
  const blocked: boolean[] = new Array<boolean>(total).fill(false);
  const cost: number[] = new Array<number>(total).fill(1);
  const partner: number[] = new Array<number>(total).fill(-1);
  const portals = new Map<string, number[]>();
  let start = -1;
  let end = -1;
  let sCount = 0;
  let eCount = 0;

  for (let r = 0; r < h; r++) {
    const row = grid[r];
    for (let c = 0; c < w; c++) {
      const ch = row[c];
      const idx = r * w + c;
      if (ch === "#") {
        blocked[idx] = true;
      } else if (ch === ".") {
        cost[idx] = 1;
      } else if (ch === "S") {
        sCount++;
        start = idx;
        cost[idx] = 1;
      } else if (ch === "E") {
        eCount++;
        end = idx;
        cost[idx] = 1;
      } else if (ch >= "1" && ch <= "9" && ch.length === 1) {
        cost[idx] = ch.charCodeAt(0) - 48;
      } else if (ch >= "a" && ch <= "z" && ch.length === 1) {
        cost[idx] = 1;
        const list = portals.get(ch);
        if (list) {
          list.push(idx);
        } else {
          portals.set(ch, [idx]);
        }
      } else {
        throw new GridError(`unrecognized character: ${ch}`);
      }
    }
  }

  if (sCount !== 1) {
    throw new GridError("map must contain exactly one S");
  }
  if (eCount !== 1) {
    throw new GridError("map must contain exactly one E");
  }

  for (const [, list] of portals) {
    if (list.length !== 2) {
      throw new GridError("each portal letter must appear exactly twice");
    }
    partner[list[0]] = list[1];
    partner[list[1]] = list[0];
  }

  return { h, w, blocked, cost, partner, start, end };
}

function dijkstra(g: ParsedGrid): { dist: number[]; prev: number[] } {
  const total = g.h * g.w;
  const dist: number[] = new Array<number>(total).fill(Infinity);
  const prev: number[] = new Array<number>(total).fill(-1);
  const heap = new MinHeap();
  dist[g.start] = 0;
  heap.push(0, g.start);

  while (heap.size() > 0) {
    const [d, u] = heap.pop();
    if (d > dist[u]) continue;
    const r = Math.floor(u / g.w);
    const c = u % g.w;

    const neighbors: number[] = [];
    if (r > 0) neighbors.push(u - g.w);
    if (r < g.h - 1) neighbors.push(u + g.w);
    if (c > 0) neighbors.push(u - 1);
    if (c < g.w - 1) neighbors.push(u + 1);

    for (const v of neighbors) {
      if (g.blocked[v]) continue;
      const nd = d + g.cost[v];
      if (nd < dist[v]) {
        dist[v] = nd;
        prev[v] = u;
        heap.push(nd, v);
      }
    }

    const p = g.partner[u];
    if (p >= 0) {
      const nd = d + 1;
      if (nd < dist[p]) {
        dist[p] = nd;
        prev[p] = u;
        heap.push(nd, p);
      }
    }
  }

  return { dist, prev };
}

export function shortestRoute(
  grid: string[]
): { cost: number; path: [number, number][] } | null {
  const g = parse(grid);
  const { dist, prev } = dijkstra(g);
  if (dist[g.end] === Infinity) {
    return null;
  }
  const indices: number[] = [];
  for (let x = g.end; x !== -1; x = prev[x]) {
    indices.push(x);
  }
  indices.reverse();
  const path: [number, number][] = indices.map(
    (x): [number, number] => [Math.floor(x / g.w), x % g.w]
  );
  return { cost: dist[g.end], path };
}

export function reachableWithin(grid: string[], budget: number): number {
  const g = parse(grid);
  const { dist } = dijkstra(g);
  let count = 0;
  for (const d of dist) {
    if (d <= budget) count++;
  }
  return count;
}
