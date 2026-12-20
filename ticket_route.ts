export type Ticket = readonly [string, string];

function cmp(a: string, b: string): number {
  return a < b ? -1 : a > b ? 1 : 0;
}

// Net excess per city: (tickets leaving) - (tickets arriving). Self-loops net to 0.
function excessOf(tickets: readonly Ticket[]): Map<string, number> {
  const e = new Map<string, number>();
  for (const [from, to] of tickets) {
    e.set(from, (e.get(from) ?? 0) + 1);
    e.set(to, (e.get(to) ?? 0) - 1);
  }
  return e;
}

// Classifies the degree pattern for an Euler trail.
// ok=false: no trail can exist. from=null: balanced (circuit). from=city: trail must start there.
function endpoints(e: Map<string, number>): { ok: boolean; from: string | null } {
  const plus: string[] = [];
  let minus = 0;
  for (const [node, v] of e) {
    if (v === 0) continue;
    if (v === 1) plus.push(node);
    else if (v === -1) minus++;
    else return { ok: false, from: null };
  }
  if (plus.length === 0 && minus === 0) return { ok: true, from: null };
  if (plus.length === 1 && minus === 1) return { ok: true, from: plus[0] };
  return { ok: false, from: null };
}

// Union-find over cities; returns a map city -> component root.
function componentRoots(tickets: readonly Ticket[]): Map<string, string> {
  const parent = new Map<string, string>();
  for (const [from, to] of tickets) {
    parent.set(from, from);
    parent.set(to, to);
  }
  const find = (node: string): string => {
    let x = node;
    while (parent.get(x) !== x) {
      const p = parent.get(x) as string;
      const gp = parent.get(p) as string;
      parent.set(x, gp);
      x = gp;
    }
    return x;
  };
  for (const [from, to] of tickets) {
    const ra = find(from);
    const rb = find(to);
    if (ra !== rb) parent.set(ra, rb);
  }
  const result = new Map<string, string>();
  for (const node of parent.keys()) result.set(node, find(node));
  return result;
}

export function rebuild(tickets: Ticket[], start: string): string[] | null {
  if (tickets.length === 0) return [start];
  const r = endpoints(excessOf(tickets));
  if (!r.ok) return null;
  if (r.from !== null && r.from !== start) return null;

  const adj = new Map<string, string[]>();
  for (const [from, to] of tickets) {
    let list = adj.get(from);
    if (!list) {
      list = [];
      adj.set(from, list);
    }
    list.push(to);
  }
  for (const list of adj.values()) list.sort(cmp);

  // Iterative Hierholzer, taking the smallest unused destination first.
  const ptr = new Map<string, number>();
  const stack: string[] = [start];
  const route: string[] = [];
  while (stack.length > 0) {
    const u = stack[stack.length - 1];
    const list = adj.get(u);
    const i = ptr.get(u) ?? 0;
    if (list !== undefined && i < list.length) {
      ptr.set(u, i + 1);
      stack.push(list[i]);
    } else {
      stack.pop();
      route.push(u);
    }
  }
  route.reverse();
  if (route.length !== tickets.length + 1) return null;
  return route;
}

export function possibleStarts(tickets: Ticket[]): string[] {
  if (tickets.length === 0) return [];
  const roots = componentRoots(tickets);
  const rootSet = new Set<string>(roots.values());
  if (rootSet.size !== 1) return [];
  const e = excessOf(tickets);
  const r = endpoints(e);
  if (!r.ok) return [];
  if (r.from !== null) return [r.from];
  return Array.from(e.keys()).sort(cmp);
}

export function missingTickets(tickets: Ticket[]): number {
  if (tickets.length === 0) return 0;
  const e = excessOf(tickets);
  const roots = componentRoots(tickets);

  let S = 0;
  for (const v of e.values()) {
    if (v > 0) S += v;
  }

  const unbalancedRoots = new Set<string>();
  for (const [node, v] of e) {
    if (v !== 0) unbalancedRoots.add(roots.get(node) as string);
  }
  const allRoots = new Set<string>(roots.values());
  let B = 0;
  for (const root of allRoots) {
    if (!unbalancedRoots.has(root)) B++;
  }

  if (S === 0) {
    // All components balanced: connecting k of them needs k-1 added tickets.
    return allRoots.size - 1;
  }
  return S - 1 + B;
}
