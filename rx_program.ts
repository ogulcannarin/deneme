import { PatternError } from './rx_syntax';
import type { AssertKind, CharTest, Node } from './rx_syntax';

export interface Program {
  insts: Inst[];
  groupCount: number;
  names: [string, number][];
}

export type Inst =
  | { op: 'char'; test: CharTest }
  | { op: 'assert'; which: AssertKind }
  | { op: 'split'; x: number; y: number }
  | { op: 'jmp'; x: number }
  | { op: 'save'; slot: number }
  | { op: 'match' };

type Split = { op: 'split'; x: number; y: number };
type Jmp = { op: 'jmp'; x: number };

const MAX_INSTS = 200000;

function emit(node: Node, out: Inst[]): void {
  if (out.length > MAX_INSTS) throw new PatternError('pattern too large', 0);
  if (node.kind === 'char') {
    out.push({ op: 'char', test: node.test });
    return;
  }
  if (node.kind === 'assert') {
    out.push({ op: 'assert', which: node.which });
    return;
  }
  if (node.kind === 'group') {
    if (node.index === null) {
      emit(node.body, out);
      return;
    }
    out.push({ op: 'save', slot: 2 * node.index });
    emit(node.body, out);
    out.push({ op: 'save', slot: 2 * node.index + 1 });
    return;
  }
  if (node.kind === 'seq') {
    for (const it of node.items) emit(it, out);
    return;
  }
  if (node.kind === 'alt') {
    const jumps: Jmp[] = [];
    const last = node.alts.length - 1;
    for (let i = 0; i < last; i++) {
      const sp: Split = { op: 'split', x: out.length + 1, y: 0 };
      out.push(sp);
      emit(node.alts[i], out);
      const j: Jmp = { op: 'jmp', x: 0 };
      out.push(j);
      jumps.push(j);
      sp.y = out.length;
    }
    emit(node.alts[last], out);
    for (const j of jumps) j.x = out.length;
    return;
  }
  // repetition
  const min = node.min;
  const max = node.max;
  const lazy = node.lazy;
  for (let i = 0; i < min; i++) emit(node.body, out);
  if (max === null) {
    const loop = out.length;
    const sp: Split = { op: 'split', x: loop + 1, y: 0 };
    out.push(sp);
    emit(node.body, out);
    out.push({ op: 'jmp', x: loop });
    const exit = out.length;
    if (lazy) {
      sp.x = exit;
      sp.y = loop + 1;
    } else {
      sp.y = exit;
    }
    return;
  }
  const pending: [Split, number][] = [];
  for (let i = min; i < max; i++) {
    const s = out.length;
    const sp: Split = { op: 'split', x: s + 1, y: 0 };
    out.push(sp);
    pending.push([sp, s]);
    emit(node.body, out);
  }
  const exit = out.length;
  for (const [sp, s] of pending) {
    if (lazy) {
      sp.x = exit;
      sp.y = s + 1;
    } else {
      sp.y = exit;
    }
  }
}

function collect(node: Node, names: [string, number][]): number {
  if (node.kind === 'group') {
    if (node.index !== null && node.name !== null) names.push([node.name, node.index]);
    const own = node.index ?? 0;
    return Math.max(own, collect(node.body, names));
  }
  if (node.kind === 'seq') {
    let best = 0;
    for (const it of node.items) best = Math.max(best, collect(it, names));
    return best;
  }
  if (node.kind === 'alt') {
    let best = 0;
    for (const a of node.alts) best = Math.max(best, collect(a, names));
    return best;
  }
  if (node.kind === 'rep') return collect(node.body, names);
  return 0;
}

export function compile(node: Node): Program {
  const insts: Inst[] = [];
  emit(node, insts);
  insts.push({ op: 'match' });
  const names: [string, number][] = [];
  const groupCount = collect(node, names);
  return { insts, groupCount, names };
}
