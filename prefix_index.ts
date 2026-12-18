interface TrieNode {
  children: Map<string, TrieNode>;
  count: number;
  weight: number;
}

function makeNode(): TrieNode {
  return { children: new Map<string, TrieNode>(), count: 0, weight: 0 };
}

// Adds weight to the word lw (already lower-cased, non-empty) under root.
function insertWord(root: TrieNode, lw: string, weight: number): void {
  const path: TrieNode[] = [root];
  let node: TrieNode = root;
  for (const ch of lw) {
    let next = node.children.get(ch);
    if (next === undefined) {
      next = makeNode();
      node.children.set(ch, next);
    }
    path.push(next);
    node = next;
  }
  const isNew = node.weight === 0;
  node.weight += weight;
  if (isNew) {
    for (const p of path) {
      p.count += 1;
    }
  }
}

export class PrefixIndex {
  private root: TrieNode = makeNode();

  // Returns the node path from the root to the end of lp, or undefined.
  private findPath(lp: string): TrieNode[] | undefined {
    const path: TrieNode[] = [this.root];
    let node: TrieNode = this.root;
    for (const ch of lp) {
      const next = node.children.get(ch);
      if (next === undefined) {
        return undefined;
      }
      path.push(next);
      node = next;
    }
    return path;
  }

  private findNode(lp: string): TrieNode | undefined {
    const path = this.findPath(lp);
    return path === undefined ? undefined : path[path.length - 1];
  }

  // Collects every stored word under node, given that node's string is base.
  private collect(node: TrieNode, base: string): Array<{ word: string; weight: number }> {
    const out: Array<{ word: string; weight: number }> = [];
    const stack: Array<{ node: TrieNode; word: string }> = [{ node, word: base }];
    while (stack.length > 0) {
      const item = stack.pop();
      if (item === undefined) {
        break;
      }
      if (item.node.weight > 0) {
        out.push({ word: item.word, weight: item.node.weight });
      }
      for (const [ch, child] of item.node.children) {
        stack.push({ node: child, word: item.word + ch });
      }
    }
    return out;
  }

  add(word: string, weight: number): void {
    if (typeof word !== 'string' || word.length === 0) {
      throw new RangeError('word must be a non-empty string');
    }
    if (!Number.isInteger(weight) || weight < 1) {
      throw new RangeError('weight must be a positive integer');
    }
    insertWord(this.root, word.toLowerCase(), weight);
  }

  remove(word: string): boolean {
    const lw = String(word).toLowerCase();
    const path = this.findPath(lw);
    if (path === undefined) {
      return false;
    }
    const node = path[path.length - 1];
    if (node.weight === 0) {
      return false;
    }
    node.weight = 0;
    for (const p of path) {
      p.count -= 1;
    }
    // Prune nodes that no longer lead to any word.
    const chars = [...lw];
    for (let i = path.length - 1; i >= 1; i--) {
      if (path[i].count === 0) {
        path[i - 1].children.delete(chars[i - 1]);
      }
    }
    return true;
  }

  weight(word: string): number {
    const node = this.findNode(String(word).toLowerCase());
    return node === undefined ? 0 : node.weight;
  }

  size(): number {
    return this.root.count;
  }

  complete(prefix: string, k: number): string[] {
    if (!(k > 0)) {
      return [];
    }
    const limit = Math.floor(k);
    if (limit < 1) {
      return [];
    }
    const lp = String(prefix).toLowerCase();
    const start = this.findNode(lp);
    if (start === undefined) {
      return [];
    }
    const found = this.collect(start, lp);
    found.sort((a, b) => {
      if (a.weight !== b.weight) {
        return b.weight - a.weight;
      }
      if (a.word < b.word) {
        return -1;
      }
      if (a.word > b.word) {
        return 1;
      }
      return 0;
    });
    return found.slice(0, limit).map((e) => e.word);
  }

  countPrefix(prefix: string): number {
    const node = this.findNode(String(prefix).toLowerCase());
    return node === undefined ? 0 : node.count;
  }

  decay(factor: number): void {
    if (typeof factor !== 'number' || !(factor > 0 && factor < 1)) {
      throw new RangeError('factor must be greater than 0 and less than 1');
    }
    const entries = this.collect(this.root, '');
    const fresh = makeNode();
    for (const e of entries) {
      const nw = Math.floor(e.weight * factor);
      if (nw > 0) {
        insertWord(fresh, e.word, nw);
      }
    }
    this.root = fresh;
  }
}
