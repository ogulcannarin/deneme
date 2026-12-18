export interface Account { name: string; emails: string[] }

/**
 * Normalises an e-mail for comparison: trimmed and lower-cased.
 */
function normaliseEmail(email: string): string {
  return email.trim().toLowerCase();
}

/**
 * Union-find root lookup with iterative path halving (no recursion).
 */
function find(parent: Int32Array, x: number): number {
  let i = x;
  while (parent[i] !== i) {
    parent[i] = parent[parent[i]];
    i = parent[i];
  }
  return i;
}

function union(parent: Int32Array, a: number, b: number): void {
  const ra = find(parent, a);
  const rb = find(parent, b);
  if (ra === rb) return;
  // Keep the smaller index as root so roots stay tied to first-input position.
  if (ra < rb) {
    parent[rb] = ra;
  } else {
    parent[ra] = rb;
  }
}

interface Analysis {
  /** Groups of input indices, each group in increasing index order, groups ordered by first index. */
  groups: number[][];
  /** Normalised, non-blank e-mails of each input account (same indices as input). */
  normalised: string[][];
}

function analyse(accounts: Account[]): Analysis {
  const n = accounts.length;
  const parent = new Int32Array(n);
  for (let i = 0; i < n; i++) parent[i] = i;

  const normalised: string[][] = new Array(n);
  const owner = new Map<string, number>();

  for (let i = 0; i < n; i++) {
    const list: string[] = [];
    for (const raw of accounts[i].emails) {
      const e = normaliseEmail(raw);
      if (e === '') continue;
      list.push(e);
      const prev = owner.get(e);
      if (prev === undefined) {
        owner.set(e, i);
      } else {
        union(parent, prev, i);
      }
    }
    normalised[i] = list;
  }

  const byRoot = new Map<number, number[]>();
  for (let i = 0; i < n; i++) {
    const r = find(parent, i);
    let g = byRoot.get(r);
    if (g === undefined) {
      g = [];
      byRoot.set(r, g);
    }
    g.push(i);
  }

  const groups: number[][] = [];
  const emitted = new Set<number>();
  for (let i = 0; i < n; i++) {
    const r = find(parent, i);
    if (emitted.has(r)) continue;
    emitted.add(r);
    const g = byRoot.get(r);
    if (g !== undefined) groups.push(g);
  }

  return { groups, normalised };
}

export function mergeAccounts(accounts: Account[]): Account[] {
  const { groups, normalised } = analyse(accounts);
  const result: Account[] = [];
  for (const g of groups) {
    const name = accounts[g[0]].name;
    const set = new Set<string>();
    for (const idx of g) {
      for (const e of normalised[idx]) set.add(e);
    }
    const emails = Array.from(set);
    emails.sort();
    result.push({ name, emails });
  }
  return result;
}

export function nameConflicts(accounts: Account[]): string[][] {
  const { groups } = analyse(accounts);
  const conflicts: string[][] = [];
  for (const g of groups) {
    if (g.length < 2) continue;
    const names = new Set<string>();
    for (const idx of g) names.add(accounts[idx].name);
    if (names.size < 2) continue;
    const sorted = Array.from(names);
    sorted.sort();
    conflicts.push(sorted);
  }
  return conflicts;
}
