import { parseRef, formatRef, expandRange } from './sheet_refs';

type Res =
  | { t: 'n'; v: number }
  | { t: 's'; v: string }
  | { t: 'e'; code: string }
  | { t: 'c' }
  | { t: 'x' };

const CYC: Res = { t: 'c' };
const EMPTY: Res = { t: 'x' };

type Node =
  | { k: 'num'; v: number }
  | { k: 'ref'; key: string }
  | { k: 'range'; keys: string[] }
  | { k: 'neg'; e: Node }
  | { k: 'bin'; op: '+' | '-' | '*' | '/'; l: Node; r: Node }
  | { k: 'call'; fn: 'SUM' | 'MIN' | 'MAX'; args: Node[] };

type Tok =
  | { k: 'num'; v: number }
  | { k: 'ref'; key: string }
  | { k: 'range'; keys: string[] }
  | { k: 'name'; s: string }
  | { k: 'op'; s: string };

class ParseFail extends Error {}

interface Ctx {
  cells: Map<string, string>;
  stack: Set<string>;
  memo: Map<string, Res>;
}

function normRef(text: string): string {
  const p = parseRef(text);
  return formatRef(p.col, p.row);
}

function tokenize(src: string): Tok[] {
  const toks: Tok[] = [];
  let i = 0;
  while (i < src.length) {
    const ch = src.charAt(i);
    if (/\s/.test(ch)) {
      i++;
      continue;
    }
    const rest = src.slice(i);
    let m = /^[A-Z]+[0-9]+(?::[A-Z]+[0-9]+)?/.exec(rest);
    if (m !== null) {
      const text = m[0];
      if (text.indexOf(':') >= 0) {
        toks.push({ k: 'range', keys: expandRange(text) });
      } else {
        toks.push({ k: 'ref', key: normRef(text) });
      }
      i += text.length;
      continue;
    }
    m = /^(?:[0-9]+[.]?[0-9]*|[.][0-9]+)(?:[eE][+-]?[0-9]+)?/.exec(rest);
    if (m !== null) {
      toks.push({ k: 'num', v: Number(m[0]) });
      i += m[0].length;
      continue;
    }
    m = /^[A-Z]+/.exec(rest);
    if (m !== null) {
      toks.push({ k: 'name', s: m[0] });
      i += m[0].length;
      continue;
    }
    if ('+-*/(),'.indexOf(ch) >= 0) {
      toks.push({ k: 'op', s: ch });
      i++;
      continue;
    }
    throw new ParseFail('unexpected character');
  }
  return toks;
}

function parseFormula(src: string): Node {
  const toks = tokenize(src);
  let pos = 0;

  function curOp(): string | null {
    const t = toks[pos];
    if (t !== undefined && t.k === 'op') {
      return t.s;
    }
    return null;
  }

  function expr(): Node {
    let n = term();
    let op = curOp();
    while (op === '+' || op === '-') {
      pos++;
      const r = term();
      n = { k: 'bin', op: op as '+' | '-', l: n, r: r };
      op = curOp();
    }
    return n;
  }

  function term(): Node {
    let n = unary();
    let op = curOp();
    while (op === '*' || op === '/') {
      pos++;
      const r = unary();
      n = { k: 'bin', op: op as '*' | '/', l: n, r: r };
      op = curOp();
    }
    return n;
  }

  function unary(): Node {
    if (curOp() === '-') {
      pos++;
      return { k: 'neg', e: unary() };
    }
    return primary();
  }

  function primary(): Node {
    const t = toks[pos];
    if (t === undefined) {
      throw new ParseFail('unexpected end');
    }
    pos++;
    if (t.k === 'num') {
      return { k: 'num', v: t.v };
    }
    if (t.k === 'ref') {
      return { k: 'ref', key: t.key };
    }
    if (t.k === 'op' && t.s === '(') {
      const e = expr();
      if (curOp() !== ')') {
        throw new ParseFail('expected )');
      }
      pos++;
      return e;
    }
    if (t.k === 'name') {
      if (t.s !== 'SUM' && t.s !== 'MIN' && t.s !== 'MAX') {
        throw new ParseFail('unknown name');
      }
      if (curOp() !== '(') {
        throw new ParseFail('expected (');
      }
      pos++;
      const args: Node[] = [];
      for (;;) {
        const a = toks[pos];
        if (a !== undefined && a.k === 'range') {
          pos++;
          args.push({ k: 'range', keys: a.keys });
        } else {
          args.push(expr());
        }
        const sep = curOp();
        if (sep === ',') {
          pos++;
          continue;
        }
        if (sep === ')') {
          pos++;
          break;
        }
        throw new ParseFail('expected , or )');
      }
      return { k: 'call', fn: t.s as 'SUM' | 'MIN' | 'MAX', args: args };
    }
    throw new ParseFail('unexpected token');
  }

  const ast = expr();
  if (pos !== toks.length) {
    throw new ParseFail('trailing tokens');
  }
  return ast;
}

function parseNumeric(raw: string): number | null {
  if (raw.trim() === '') {
    return null;
  }
  const v = Number(raw);
  return Number.isNaN(v) ? null : v;
}

function operand(r: Res): Res {
  if (r.t === 's') {
    return { t: 'e', code: '#VALUE' };
  }
  if (r.t === 'x') {
    return { t: 'n', v: 0 };
  }
  return r;
}

function evalCell(key: string, ctx: Ctx): Res {
  const memo = ctx.memo.get(key);
  if (memo !== undefined) {
    return memo;
  }
  if (ctx.stack.has(key)) {
    return CYC;
  }
  const raw = ctx.cells.get(key);
  if (raw === undefined) {
    return EMPTY;
  }
  const num = parseNumeric(raw);
  if (num !== null) {
    return { t: 'n', v: num };
  }
  if (raw.charAt(0) !== '=') {
    return { t: 's', v: raw };
  }
  let ast: Node | null = null;
  try {
    ast = parseFormula(raw.slice(1));
  } catch {
    ast = null;
  }
  let r: Res;
  if (ast === null) {
    r = { t: 'e', code: '#PARSE' };
  } else {
    ctx.stack.add(key);
    r = evalNode(ast, ctx);
    ctx.stack.delete(key);
  }
  ctx.memo.set(key, r);
  return r;
}

function evalNode(n: Node, ctx: Ctx): Res {
  if (n.k === 'num') {
    return { t: 'n', v: n.v };
  }
  if (n.k === 'ref') {
    const r = evalCell(n.key, ctx);
    if (r.t === 'x') {
      return { t: 'n', v: 0 };
    }
    return r;
  }
  if (n.k === 'range') {
    return { t: 'e', code: '#PARSE' };
  }
  if (n.k === 'neg') {
    const r = operand(evalNode(n.e, ctx));
    if (r.t === 'n') {
      return { t: 'n', v: -r.v };
    }
    return r;
  }
  if (n.k === 'bin') {
    const l = operand(evalNode(n.l, ctx));
    const r = operand(evalNode(n.r, ctx));
    if (l.t === 'c' || r.t === 'c') {
      return CYC;
    }
    if (l.t === 'e') {
      return l;
    }
    if (r.t === 'e') {
      return r;
    }
    if (l.t !== 'n' || r.t !== 'n') {
      return { t: 'e', code: '#VALUE' };
    }
    if (n.op === '+') {
      return { t: 'n', v: l.v + r.v };
    }
    if (n.op === '-') {
      return { t: 'n', v: l.v - r.v };
    }
    if (n.op === '*') {
      return { t: 'n', v: l.v * r.v };
    }
    if (r.v === 0) {
      return { t: 'e', code: '#DIV0' };
    }
    return { t: 'n', v: l.v / r.v };
  }
  // call
  const items: Res[] = [];
  for (const a of n.args) {
    if (a.k === 'range') {
      for (const key of a.keys) {
        items.push(evalCell(key, ctx));
      }
    } else {
      items.push(evalNode(a, ctx));
    }
  }
  let cyc = false;
  let err: string | null = null;
  const nums: number[] = [];
  for (const r of items) {
    if (r.t === 'c') {
      cyc = true;
    } else if (r.t === 'e') {
      if (err === null) {
        err = r.code;
      }
    } else if (r.t === 's') {
      if (err === null) {
        err = '#VALUE';
      }
    } else if (r.t === 'n') {
      nums.push(r.v);
    }
  }
  if (cyc) {
    return CYC;
  }
  if (err !== null) {
    return { t: 'e', code: err };
  }
  if (n.fn === 'SUM') {
    let total = 0;
    for (const v of nums) {
      total += v;
    }
    return { t: 'n', v: total };
  }
  if (nums.length === 0) {
    return { t: 'n', v: 0 };
  }
  let best = nums[0];
  for (const v of nums) {
    if (n.fn === 'MIN' ? v < best : v > best) {
      best = v;
    }
  }
  return { t: 'n', v: best };
}

export class Sheet {
  private readonly cells = new Map<string, string>();

  set(ref: string, raw: string): void {
    const key = normRef(ref);
    if (raw === '') {
      this.cells.delete(key);
    } else {
      this.cells.set(key, raw);
    }
  }

  get(ref: string): number | string {
    const key = normRef(ref);
    const ctx: Ctx = {
      cells: this.cells,
      stack: new Set<string>(),
      memo: new Map<string, Res>(),
    };
    const r = evalCell(key, ctx);
    if (r.t === 'n') {
      return r.v;
    }
    if (r.t === 's') {
      return r.v;
    }
    if (r.t === 'e') {
      return r.code;
    }
    if (r.t === 'c') {
      return '#CYCLE';
    }
    return 0;
  }
}
