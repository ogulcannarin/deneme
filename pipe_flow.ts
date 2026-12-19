export interface Pipe { from: string; to: string; capacity: number }
export interface FlowPlan { total: number; flows: number[]; bottleneck: number[] }

class Graph {
  to: number[] = [];
  cap: number[] = [];
  adj: number[][];
  constructor(n: number) {
    this.adj = [];
    for (let i = 0; i < n; i++) this.adj.push([]);
  }
  add(u: number, v: number, c: number): number {
    const e = this.to.length;
    this.to.push(v);
    this.cap.push(c);
    this.adj[u].push(e);
    this.to.push(u);
    this.cap.push(0);
    this.adj[v].push(e + 1);
    return e;
  }
}

interface Prepared {
  ids: Map<string, number>;
  n: number;
  ends: Array<[number, number]>;
}

function validate(pipes: Pipe[], source: string, sink: string): void {
  if (source === sink) {
    throw new RangeError("source and sink must be different");
  }
  for (const p of pipes) {
    if (!Number.isInteger(p.capacity) || p.capacity < 0) {
      throw new RangeError("capacity must be a whole number >= 0");
    }
  }
}

function prepare(pipes: Pipe[]): Prepared {
  const ids = new Map<string, number>();
  const idOf = (name: string): number => {
    let id = ids.get(name);
    if (id === undefined) {
      id = ids.size;
      ids.set(name, id);
    }
    return id;
  };
  const ends: Array<[number, number]> = [];
  for (const p of pipes) {
    ends.push([idOf(p.from), idOf(p.to)]);
  }
  return { ids, n: ids.size, ends };
}

interface RunResult {
  total: number;
  graph: Graph;
  edgeOf: number[];
}

function run(
  prep: Prepared,
  pipes: Pipe[],
  s: number,
  t: number,
  overrideIndex: number,
  overrideCap: number
): RunResult {
  const g = new Graph(prep.n);
  const edgeOf: number[] = [];
  for (let i = 0; i < pipes.length; i++) {
    const [u, v] = prep.ends[i];
    if (u === v) {
      edgeOf.push(-1);
      continue;
    }
    const c = i === overrideIndex ? overrideCap : pipes[i].capacity;
    edgeOf.push(g.add(u, v, c));
  }

  const level = new Array<number>(prep.n).fill(-1);
  const it = new Array<number>(prep.n).fill(0);

  const bfs = (): boolean => {
    level.fill(-1);
    level[s] = 0;
    const queue: number[] = [s];
    let head = 0;
    while (head < queue.length) {
      const u = queue[head++];
      for (const e of g.adj[u]) {
        const v = g.to[e];
        if (g.cap[e] > 0 && level[v] < 0) {
          level[v] = level[u] + 1;
          queue.push(v);
        }
      }
    }
    return level[t] >= 0;
  };

  const dfs = (u: number, f: number): number => {
    if (u === t) return f;
    for (; it[u] < g.adj[u].length; it[u]++) {
      const e = g.adj[u][it[u]];
      const v = g.to[e];
      if (g.cap[e] > 0 && level[v] === level[u] + 1) {
        const d = dfs(v, Math.min(f, g.cap[e]));
        if (d > 0) {
          g.cap[e] -= d;
          g.cap[e ^ 1] += d;
          return d;
        }
      }
    }
    return 0;
  };

  let total = 0;
  if (s !== t) {
    while (bfs()) {
      it.fill(0);
      let f = dfs(s, Infinity);
      while (f > 0) {
        total += f;
        f = dfs(s, Infinity);
      }
    }
  }
  return { total, graph: g, edgeOf };
}

function zeroPlan(pipes: Pipe[]): FlowPlan {
  return { total: 0, flows: pipes.map(() => 0), bottleneck: [] };
}

export function maxFlow(pipes: Pipe[], source: string, sink: string): FlowPlan {
  validate(pipes, source, sink);
  const prep = prepare(pipes);
  const s = prep.ids.get(source);
  const t = prep.ids.get(sink);
  if (s === undefined || t === undefined) return zeroPlan(pipes);

  const res = run(prep, pipes, s, t, -1, 0);
  const g = res.graph;

  const flows = pipes.map((_, i) => {
    const e = res.edgeOf[i];
    return e < 0 ? 0 : g.cap[e ^ 1];
  });

  // Residual reachability from the source gives the set S.
  const reach = new Array<boolean>(prep.n).fill(false);
  reach[s] = true;
  const queue: number[] = [s];
  let head = 0;
  while (head < queue.length) {
    const u = queue[head++];
    for (const e of g.adj[u]) {
      const v = g.to[e];
      if (g.cap[e] > 0 && !reach[v]) {
        reach[v] = true;
        queue.push(v);
      }
    }
  }

  const bottleneck: number[] = [];
  for (let i = 0; i < pipes.length; i++) {
    const [u, v] = prep.ends[i];
    if (pipes[i].capacity > 0 && reach[u] && !reach[v]) {
      bottleneck.push(i);
    }
  }

  return { total: res.total, flows, bottleneck };
}

export function upgradeGains(pipes: Pipe[], source: string, sink: string): number[] {
  validate(pipes, source, sink);
  const prep = prepare(pipes);
  const s = prep.ids.get(source);
  const t = prep.ids.get(sink);
  if (s === undefined || t === undefined) return pipes.map(() => 0);

  const base = run(prep, pipes, s, t, -1, 0).total;
  let sum = 0;
  for (const p of pipes) sum += p.capacity;
  const big = sum + 1;

  return pipes.map((_, i) => {
    const [u, v] = prep.ends[i];
    if (u === v) return 0;
    const boosted = run(prep, pipes, s, t, i, big).total;
    if (boosted >= big) return Infinity;
    return boosted - base;
  });
}
