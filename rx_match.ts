import type { Program } from './rx_program';
import type { AssertKind } from './rx_syntax';

export type Match = {
  index: number;
  end: number;
  text: string;
  groups: (string | null)[];
  named: Record<string, string | null>;
};

interface Th {
  pc: number;
  caps: number[];
}

function isWordCode(c: number): boolean {
  return (c >= 48 && c <= 57) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c === 95;
}

function wordAt(s: string, i: number): boolean {
  if (i < 0 || i >= s.length) return false;
  return isWordCode(s.charCodeAt(i));
}

function holds(which: AssertKind, s: string, pos: number): boolean {
  if (which === 'bol') return pos === 0;
  if (which === 'eol') return pos === s.length;
  const before = wordAt(s, pos - 1);
  const after = wordAt(s, pos);
  return which === 'wb' ? before !== after : before === after;
}

// Pike VM: linear in text length times program size, leftmost-first priority.
export function run(program: Program, text: string, from: number): Match | null {
  const insts = program.insts;
  const m = insts.length;
  const n = text.length;
  const nslots = 2 * (program.groupCount + 1);
  const visited = new Int32Array(m);
  let gen = 0;

  const addThread = (list: Th[], pc0: number, at: number, caps0: number[], g: number): void => {
    const stack: Th[] = [{ pc: pc0, caps: caps0 }];
    while (stack.length > 0) {
      const t = stack.pop();
      if (t === undefined) break;
      if (visited[t.pc] === g) continue;
      visited[t.pc] = g;
      const ins = insts[t.pc];
      if (ins.op === 'jmp') {
        stack.push({ pc: ins.x, caps: t.caps });
      } else if (ins.op === 'split') {
        stack.push({ pc: ins.y, caps: t.caps });
        stack.push({ pc: ins.x, caps: t.caps });
      } else if (ins.op === 'save') {
        const c = t.caps.slice();
        c[ins.slot] = at;
        stack.push({ pc: t.pc + 1, caps: c });
      } else if (ins.op === 'assert') {
        if (holds(ins.which, text, at)) stack.push({ pc: t.pc + 1, caps: t.caps });
      } else {
        list.push(t);
      }
    }
  };

  let clist: Th[] = [];
  gen++;
  let cg = gen;
  let matched: number[] | null = null;
  for (let pos = from; ; pos++) {
    if (matched === null) {
      const c0 = new Array<number>(nslots).fill(-1);
      c0[0] = pos;
      addThread(clist, 0, pos, c0, cg);
    }
    gen++;
    const ng = gen;
    const nlist: Th[] = [];
    for (const t of clist) {
      const ins = insts[t.pc];
      if (ins.op === 'match') {
        const c = t.caps.slice();
        c[1] = pos;
        matched = c;
        break;
      }
      if (ins.op === 'char' && pos < n && ins.test(text.charCodeAt(pos))) {
        addThread(nlist, t.pc + 1, pos + 1, t.caps, ng);
      }
    }
    if (pos >= n) break;
    if (matched !== null && nlist.length === 0) break;
    clist = nlist;
    cg = ng;
  }
  if (matched === null) return null;
  const caps: number[] = matched;
  const index = caps[0];
  const end = caps[1];
  const groups: (string | null)[] = [];
  for (let k = 1; k <= program.groupCount; k++) {
    const s = caps[2 * k];
    const e = caps[2 * k + 1];
    groups.push(s >= 0 && e >= 0 ? text.slice(s, e) : null);
  }
  const named: Record<string, string | null> = {};
  for (const [name, idx] of program.names) {
    named[name] = groups[idx - 1];
  }
  return { index, end, text: text.slice(index, end), groups, named };
}
