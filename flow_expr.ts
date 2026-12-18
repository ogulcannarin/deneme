export type Value = number | string | boolean | null;

export interface Vars {
  [name: string]: Value | Vars;
}

export class ExprError extends Error {
  readonly position: number;

  constructor(message: string, position: number) {
    super(message);
    this.name = 'ExprError';
    this.position = position;
  }
}

interface Tok {
  kind: 'num' | 'str' | 'name' | 'lit' | 'op' | 'eof';
  text: string;
  value: Value;
  pos: number;
}

type Node =
  | { t: 'lit'; v: Value }
  | { t: 'name'; full: string }
  | { t: 'un'; op: string; a: Node }
  | { t: 'bin'; op: string; a: Node; b: Node };

const QUOTE = String.fromCharCode(39);
const BSLASH = String.fromCharCode(92);
const CMP_OPS = ['==', '!=', '<', '<=', '>', '>='];
const TWO_CHAR_OPS = ['||', '&&', '==', '!=', '<=', '>='];
const ONE_CHAR_OPS = '<>+-*/!()';

function isDigit(c: string): boolean {
  return c >= '0' && c <= '9';
}

function isIdStart(c: string): boolean {
  return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c === '_';
}

function isIdChar(c: string): boolean {
  return isIdStart(c) || isDigit(c);
}

function tokenize(text: string): Tok[] {
  const out: Tok[] = [];
  const n = text.length;
  let i = 0;
  while (i < n) {
    const c = text.charAt(i);
    if (c.trim() === '') {
      i++;
      continue;
    }
    const start = i;
    if (isDigit(c)) {
      i++;
      while (i < n && isDigit(text.charAt(i))) i++;
      if (i + 1 < n && text.charAt(i) === '.' && isDigit(text.charAt(i + 1))) {
        i++;
        while (i < n && isDigit(text.charAt(i))) i++;
      }
      const s = text.slice(start, i);
      out.push({ kind: 'num', text: s, value: Number(s), pos: start });
      continue;
    }
    if (isIdStart(c)) {
      i++;
      while (i < n && isIdChar(text.charAt(i))) i++;
      while (i + 1 < n && text.charAt(i) === '.' && isIdStart(text.charAt(i + 1))) {
        i++;
        while (i < n && isIdChar(text.charAt(i))) i++;
      }
      const w = text.slice(start, i);
      if (w === 'true') out.push({ kind: 'lit', text: w, value: true, pos: start });
      else if (w === 'false') out.push({ kind: 'lit', text: w, value: false, pos: start });
      else if (w === 'null') out.push({ kind: 'lit', text: w, value: null, pos: start });
      else out.push({ kind: 'name', text: w, value: null, pos: start });
      continue;
    }
    if (c === QUOTE) {
      i++;
      let s = '';
      let closed = false;
      while (i < n) {
        const d = text.charAt(i);
        if (d === QUOTE) {
          closed = true;
          i++;
          break;
        }
        if (d === BSLASH) {
          const e = text.charAt(i + 1);
          if (e === QUOTE || e === BSLASH) {
            s += e;
            i += 2;
            continue;
          }
          throw new ExprError('bad escape', i);
        }
        s += d;
        i++;
      }
      if (!closed) throw new ExprError('unterminated string', start);
      out.push({ kind: 'str', text: text.slice(start, i), value: s, pos: start });
      continue;
    }
    const two = text.slice(i, i + 2);
    if (TWO_CHAR_OPS.includes(two)) {
      out.push({ kind: 'op', text: two, value: null, pos: start });
      i += 2;
      continue;
    }
    if (ONE_CHAR_OPS.includes(c)) {
      out.push({ kind: 'op', text: c, value: null, pos: start });
      i++;
      continue;
    }
    throw new ExprError('unexpected character', start);
  }
  out.push({ kind: 'eof', text: '', value: null, pos: n });
  return out;
}

class Parser {
  private readonly toks: Tok[];
  private p = 0;

  constructor(toks: Tok[]) {
    this.toks = toks;
  }

  parse(): Node {
    const node = this.parseOr();
    const t = this.peek();
    if (t.kind !== 'eof') throw new ExprError('unexpected token', t.pos);
    return node;
  }

  private peek(): Tok {
    return this.toks[this.p];
  }

  private isOp(ops: string[]): boolean {
    const t = this.peek();
    return t.kind === 'op' && ops.includes(t.text);
  }

  private parseOr(): Node {
    let a: Node = this.parseAnd();
    while (this.isOp(['||'])) {
      this.p++;
      const b = this.parseAnd();
      a = { t: 'bin', op: '||', a, b };
    }
    return a;
  }

  private parseAnd(): Node {
    let a: Node = this.parseCmp();
    while (this.isOp(['&&'])) {
      this.p++;
      const b = this.parseCmp();
      a = { t: 'bin', op: '&&', a, b };
    }
    return a;
  }

  private parseCmp(): Node {
    const a = this.parseAdd();
    if (!this.isOp(CMP_OPS)) return a;
    const op = this.peek().text;
    this.p++;
    const b = this.parseAdd();
    if (this.isOp(CMP_OPS)) throw new ExprError('chained comparison', this.peek().pos);
    return { t: 'bin', op, a, b };
  }

  private parseAdd(): Node {
    let a: Node = this.parseMul();
    while (this.isOp(['+', '-'])) {
      const op = this.peek().text;
      this.p++;
      const b = this.parseMul();
      a = { t: 'bin', op, a, b };
    }
    return a;
  }

  private parseMul(): Node {
    let a: Node = this.parseUnary();
    while (this.isOp(['*', '/'])) {
      const op = this.peek().text;
      this.p++;
      const b = this.parseUnary();
      a = { t: 'bin', op, a, b };
    }
    return a;
  }

  private parseUnary(): Node {
    if (this.isOp(['!', '-'])) {
      const op = this.peek().text;
      this.p++;
      return { t: 'un', op, a: this.parseUnary() };
    }
    return this.parsePrimary();
  }

  private parsePrimary(): Node {
    const t = this.peek();
    if (t.kind === 'num' || t.kind === 'str' || t.kind === 'lit') {
      this.p++;
      return { t: 'lit', v: t.value };
    }
    if (t.kind === 'name') {
      this.p++;
      return { t: 'name', full: t.text };
    }
    if (t.kind === 'op' && t.text === '(') {
      this.p++;
      const inner = this.parseOr();
      const c = this.peek();
      if (c.kind === 'op' && c.text === ')') {
        this.p++;
        return inner;
      }
      throw new ExprError('expected closing parenthesis', c.pos);
    }
    throw new ExprError('unexpected token', t.pos);
  }
}

function parseText(text: string): Node {
  return new Parser(tokenize(text)).parse();
}

function bad(): never {
  throw new ExprError('type or division error', -1);
}

function relate(op: string, lt: boolean, eq: boolean): boolean {
  switch (op) {
    case '<':
      return lt;
    case '<=':
      return lt || eq;
    case '>':
      return !lt && !eq;
    case '>=':
      return !lt;
  }
  return false;
}

function lookup(vars: Vars, full: string): Value {
  let cur: unknown = vars;
  for (const part of full.split('.')) {
    if (typeof cur !== 'object' || cur === null || !Object.hasOwn(cur, part)) return null;
    cur = (cur as Record<string, unknown>)[part];
  }
  if (cur === null || typeof cur === 'number' || typeof cur === 'string' || typeof cur === 'boolean') {
    return cur as Value;
  }
  return null;
}

function evalNode(n: Node, vars: Vars): Value {
  if (n.t === 'lit') return n.v;
  if (n.t === 'name') return lookup(vars, n.full);
  if (n.t === 'un') {
    const a = evalNode(n.a, vars);
    if (n.op === '!') {
      if (typeof a !== 'boolean') bad();
      return !a;
    }
    if (typeof a !== 'number') bad();
    return -a;
  }
  return evalBin(n.op, n.a, n.b, vars);
}

function evalBin(op: string, left: Node, right: Node, vars: Vars): Value {
  if (op === '&&' || op === '||') {
    const a = evalNode(left, vars);
    if (typeof a !== 'boolean') bad();
    if (op === '&&' && !a) return false;
    if (op === '||' && a) return true;
    const b = evalNode(right, vars);
    if (typeof b !== 'boolean') bad();
    return b;
  }
  const a = evalNode(left, vars);
  const b = evalNode(right, vars);
  if (op === '==') return a === b;
  if (op === '!=') return a !== b;
  if (op === '+') {
    if (typeof a === 'number' && typeof b === 'number') return a + b;
    if (typeof a === 'string' && typeof b === 'string') return a + b;
    bad();
  }
  if (op === '-' || op === '*' || op === '/') {
    if (typeof a !== 'number' || typeof b !== 'number') bad();
    if (op === '-') return a - b;
    if (op === '*') return a * b;
    if (b === 0) bad();
    return a / b;
  }
  if (typeof a === 'number' && typeof b === 'number') return relate(op, a < b, a === b);
  if (typeof a === 'string' && typeof b === 'string') return relate(op, a < b, a === b);
  bad();
}

function collect(n: Node, out: Set<string>): void {
  if (n.t === 'name') {
    out.add(n.full);
  } else if (n.t === 'un') {
    collect(n.a, out);
  } else if (n.t === 'bin') {
    collect(n.a, out);
    collect(n.b, out);
  }
}

export function evaluate(text: string, vars: Vars): Value {
  return evalNode(parseText(text), vars);
}

export function names(text: string): string[] {
  const found = new Set<string>();
  collect(parseText(text), found);
  return Array.from(found).sort();
}
