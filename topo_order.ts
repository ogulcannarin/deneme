// Topological sort (Kahn's algorithm) with alphabetical tie-breaking.
// deps[x] lists the nodes that must come before x.

export function topoSort(deps: Record<string, string[]>): string[] {
  const indeg = new Map<string, number>();
  const dependents = new Map<string, string[]>();

  const ensure = (node: string): void => {
    if (!indeg.has(node)) {
      indeg.set(node, 0);
      dependents.set(node, []);
    }
  };

  for (const key of Object.keys(deps)) {
    ensure(key);
    const list: string[] = deps[key] ?? [];
    // Deduplicate so repeated entries count once.
    for (const dep of Array.from(new Set(list))) {
      ensure(dep);
      indeg.set(key, (indeg.get(key) as number) + 1);
      (dependents.get(dep) as string[]).push(key);
    }
  }

  const ready: string[] = Array.from(indeg.keys()).filter(
    (n) => indeg.get(n) === 0,
  );
  const result: string[] = [];

  while (ready.length > 0) {
    // Keep the ready set sorted so the alphabetically smallest comes first.
    ready.sort();
    const node = ready.shift() as string;
    result.push(node);
    for (const m of dependents.get(node) as string[]) {
      const remaining = (indeg.get(m) as number) - 1;
      indeg.set(m, remaining);
      if (remaining === 0) {
        ready.push(m);
      }
    }
  }

  if (result.length !== indeg.size) {
    const done = new Set(result);
    const stuck = Array.from(indeg.keys())
      .filter((n) => !done.has(n))
      .sort();
    throw new RangeError(
      `dependency cycle detected involving: ${stuck.join(", ")}`,
    );
  }

  return result;
}
