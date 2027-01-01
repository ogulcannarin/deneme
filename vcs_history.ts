import { NotFoundError } from './vcs_store';

export type Commit = {
  id: string;
  parents: string[];
  files: Record<string, string>;
  message: string;
  author: string;
  time: number;
};

function copyCommit(c: Commit): Commit {
  return {
    id: c.id,
    parents: [...c.parents],
    files: { ...c.files },
    message: c.message,
    author: c.author,
    time: c.time,
  };
}

export class History {
  private readonly commits = new Map<string, Commit>();

  add(commit: Commit): void {
    if (this.commits.has(commit.id)) throw new Error(`commit already exists: ${commit.id}`);
    for (const p of commit.parents) {
      if (!this.commits.has(p)) throw new NotFoundError(`unknown parent ${p}`);
    }
    this.commits.set(commit.id, copyCommit(commit));
  }

  has(id: string): boolean {
    return this.commits.has(id);
  }

  get(id: string): Commit {
    return copyCommit(this.need(id));
  }

  private need(id: string): Commit {
    const c = this.commits.get(id);
    if (c === undefined) throw new NotFoundError(`unknown commit ${id}`);
    return c;
  }

  private before(a: string, b: string): boolean {
    const ta = this.need(a).time;
    const tb = this.need(b).time;
    if (ta !== tb) return ta > tb;
    return a < b;
  }

  private reachSet(id: string): Set<string> {
    this.need(id);
    const seen = new Set<string>([id]);
    const stack: string[] = [id];
    while (stack.length > 0) {
      const x = stack.pop() as string;
      for (const p of this.need(x).parents) {
        if (!seen.has(p)) {
          seen.add(p);
          stack.push(p);
        }
      }
    }
    return seen;
  }

  ancestors(id: string): string[] {
    const reach = this.reachSet(id);
    const indeg = new Map<string, number>();
    for (const x of reach) {
      for (const p of this.need(x).parents) indeg.set(p, (indeg.get(p) ?? 0) + 1);
    }
    const available: string[] = [id];
    const out: string[] = [];
    while (available.length > 0) {
      let bi = 0;
      for (let i = 1; i < available.length; i++) {
        if (this.before(available[i], available[bi])) bi = i;
      }
      const x = available.splice(bi, 1)[0];
      out.push(x);
      for (const p of this.need(x).parents) {
        const d = (indeg.get(p) ?? 0) - 1;
        indeg.set(p, d);
        if (d === 0) available.push(p);
      }
    }
    return out;
  }

  isAncestor(a: string, b: string): boolean {
    return this.reachSet(b).has(a);
  }

  mergeBases(a: string, b: string): string[] {
    const ra = this.reachSet(a);
    const rb = this.reachSet(b);
    const common: string[] = [];
    for (const x of ra) if (rb.has(x)) common.push(x);
    const dominated = new Set<string>();
    for (const y of common) {
      const stack: string[] = [];
      for (const p of this.need(y).parents) stack.push(p);
      while (stack.length > 0) {
        const x = stack.pop() as string;
        if (dominated.has(x)) continue;
        dominated.add(x);
        for (const p of this.need(x).parents) stack.push(p);
      }
    }
    return common.filter((x) => !dominated.has(x)).sort();
  }
}
