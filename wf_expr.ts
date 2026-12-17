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

type Tok =
  | { kind: 'num'; value: number; start: number }
  | { kind: 'str'; value: string; start: number }
  | { kind: 'name'; parts: string[]; start: number }
  | { kind: 'op'; op: string; start: number }
  | { kind: 'bad'; message: string; start: number }
  | { kind: 'eof'; start: number };

type Node =
  | { k: 'lit'; v: Value }
  | { k: 'name'; parts: string[] }
  | { k: 'un'; op: string; a: Node }
  | { k: 'bin'; op: string; l: Node; r: Node };

const BS = String.fromCharCode(92);
const QUOTE = String.fromCharCode(39);
const OPS2 = ['||', '&&', '==', '!=', '<=', '>='];
const OPS1 = '<>+-*/!()';
const CMP_OPS = ['==', '!=', '<', '<=', '>', '>='];

function evalError(message: string): ExprError {
  return new ExprError(message, -1);
}

function isSpace(c: string): boolean {
  return c === ' ' || c === String.fromCharCode(9) || c === String.fromCharCode(10) || c === String.fromCharCode(13);
}

function isDigit(c: string): boolean {
  return c.length === 1 && c >= '0' && c <= '9';
}

function isIdStart(c: string): boolean {
  return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z') || c === '_';
}

function isIdPart(c: string): boolean {
  return isIdStart(c) || isDigit(c);
}

function tokenize(text: string): Tok[] {
  const toks: Tok[] = [];
  const n = text.length;
  let i = 0;
  for (;;) {
    while (i < n && isSpace(text.charAt(i))) i++;
    if (i >= n) {
      toks.push({ kind: 'eof', start: n });
      return toks;
    }
    const c = text.charAt(i);
    const start = i;
    if (isDigit(c)) {
      while (isDigit(text.charAt(i))) i++;
      if (text.charAt(i) === '.' && isDigit(text.charAt(i + 1))) {
        i++;
        while (isDigit(text.charAt(i))) i++;
      }
      toks.push({ kind: 'num', value: Number(text.slice(start, i)), start });
    } else if (c === QUOTE) {
      let s = '';
      let closed = false;
      i++;
      while (i < n) {
        const ch = text.charAt(i);
        if (ch === QUOTE) {
          closed = true;
          i++;
          break;
        }
        if (ch === BS) {
          const nx = text.charAt(i + 1);
          if (nx === QUOTE || nx === BS) {
            s += nx;
            i += 2;
            continue;
          }
          if (i + 1 >= n) break;
          toks.push({ kind: 'bad', message: 'bad escape', start: i });
          return toks;
        }
        s += ch;
        i++;
      }
      if (!closed) {
        toks.push({ kind: 'bad', message: 'unterminated string', start });
        return toks;
      }
      toks.push({ kind: 'str', value: s, start });
    } else if (isIdStart(c)) {
      const parts: string[] = [];
      for (;;) {
        const ps = i;
        while (isIdPart(text.charAt(i))) i++;
        parts.push(text.slice(ps, i));
        if (text.charAt(i) !== '.') break;
        if (!isIdStart(text.charAt(i + 1))) {
          toks.push({ kind: 'bad', message: 'unexpected character', start: i });
          return toks;
        }
        i++;
      }
      toks.push({ kind: 'name', parts, start });
    } else {
      const two = text.slice(i, i + 2);
      if (OPS2.includes(two)) {
        toks.push({ kind: 'op', op: two, start });
        i += 2;
      } else if (OPS1.includes(c)) {
        toks.push({ kind: 'op', op: c, start });
        i++;
      } else {
        toks.push({ kind: 'bad', message: 'unexpected character', start: i });
        return toks;
      }
    }
  }
}

function parseTokens(toks: Tok[]): Node {
  let pos = 0;

  const peek = (): Tok => {
    const t = toks[pos] as Tok;
    if (t.kind === 'bad') throw new ExprError(t.message, t.start);
    return t;
  };

  const next = (): Tok => {
    const t = peek();
    if (t.kind !== 'eof') pos++;
    return t;
  };

  const isOp = (ops: string[]): string | null => {
    const t = peek();
    return t.kind === 'op' && ops.includes(t.op) ? t.op : null;
  };

  const primary = (): Node => {
    const t = peek();
    if (t.kind === 'num') {
      next();
      return { k: 'lit', v: t.value };
    }
    if (t.kind === 'str') {
      next();
      return { k: 'lit', v: t.value };
    }
    if (t.kind === 'name') {
      next();
      if (t.parts.length === 1) {
        const w = t.parts[0] as string;
        if (w === 'true') return { k: 'lit', v: true };
        if (w === 'false') return { k: 'lit', v: false };
        if (w === 'null') return { k: 'lit', v: null };
      }
      return { k: 'name', parts: t.parts };
    }
    if (t.kind === 'op' && t.op === '(') {
      next();
      const e = orExpr();
      const c = peek();
      if (!(c.kind === 'op' && c.op === ')')) throw new ExprError('expected closing parenthesis', c.start);
      next();
      return e;
    }
    throw new ExprError('expected value', t.start);
  };

  const unary = (): Node => {
    const op = isOp(['!', '-']);
    if (op !== null) {
      next();
      return { k: 'un', op, a: unary() };
    }
    return primary();
  };

  const mul = (): Node => {
    let left = unary();
    while (isOp(['*', '/']) !== null) {
      const op = (next() as { kind: 'op'; op: string; start: number }).op;
      left = { k: 'bin', op, l: left, r: unary() };
    }
    return left;
  };

  const add = (): Node => {
    let left = mul();
    while (isOp(['+', '-']) !== null) {
      const op = (next() as { kind: 'op'; op: string; start: number }).op;
      left = { k: 'bin', op, l: left, r: mul() };
    }
    return left;
  };

  const cmp = (): Node => {
    const left = add();
    if (isOp(CMP_OPS) === null) return left;
    const op = (next() as { kind: 'op'; op: string; start: number }).op;
    return { k: 'bin', op, l: left, r: add() };
  };

  const andExpr = (): Node => {
    let left = cmp();
    while (isOp(['&&']) !== null) {
      next();
      left = { k: 'bin', op: '&&', l: left, r: cmp() };
    }
    return left;
  };

  const orExpr = (): Node => {
    let left = andExpr();
    while (isOp(['||']) !== null) {
      next();
      left = { k: 'bin', op: '||', l: left, r: andExpr() };
    }
    return left;
  };

  const top = orExpr();
  const t = peek();
  if (t.kind !== 'eof') throw new ExprError('unexpected token', t.start);
  return top;
}

function parseText(text: string): Node {
  return parseTokens(tokenize(text));
}

function lookup(vars: Vars, parts: string[]): Value {
  let cur: unknown = vars;
  for (const part of parts) {
    if (typeof cur !== 'object' || cur === null) return null;
    if (!Object.hasOwn(cur, part)) return null;
    cur = (cur as Record<string, unknown>)[part];
  }
  if (typeof cur === 'number' || typeof cur === 'string' || typeof cur === 'boolean') return cur;
  return null;
}

function binary(op: string, l: Value, r: Value): Value {
  switch (op) {
    case '+': {
      if (typeof l === 'number' && typeof r === 'number') return l + r;
      if (typeof l === 'string' && typeof r === 'string') return l + r;
      throw evalError('+ needs two numbers or two strings');
    }
    case '-':
    case '*':
    case '/': {
      if (typeof l !== 'number' || typeof r !== 'number') throw evalError('arithmetic needs numbers');
      if (op === '-') return l - r;
      if (op === '*') return l * r;
      if (r === 0) throw evalError('division by zero');
      return l / r;
    }
    case '==':
      return l === r;
    case '!=':
      return l !== r;
    default: {
      let c: number;
      if (typeof l === 'number' && typeof r === 'number') {
        c = l < r ? -1 : l > r ? 1 : 0;
      } else if (typeof l === 'string' && typeof r === 'string') {
        c = l < r ? -1 : l > r ? 1 : 0;
      } else {
        throw evalError('comparison needs two numbers or two strings');
      }
      switch (op) {
        case '<':
          return c < 0;
        case '<=':
          return c <= 0;
        case '>':
          return c > 0;
        default:
          return c >= 0;
      }
    }
  }
}

function evalNode(node: Node, vars: Vars): Value {
  if (node.k === 'lit') return node.v;
  if (node.k === 'name') return lookup(vars, node.parts);
  if (node.k === 'un') {
    const a = evalNode(node.a, vars);
    if (node.op === '-') {
      if (typeof a !== 'number') throw evalError('unary minus needs a number');
      return -a;
    }
    if (typeof a !== 'boolean') throw evalError('! needs a boolean');
    return !a;
  }
  if (node.op === '&&' || node.op === '||') {
    const l = evalNode(node.l, vars);
    if (typeof l !== 'boolean') throw evalError('logical operator needs booleans');
    if (node.op === '&&' && !l) return false;
    if (node.op === '||' && l) return true;
    const r = evalNode(node.r, vars);
    if (typeof r !== 'boolean') throw evalError('logical operator needs booleans');
    return r;
  }
  const lv = evalNode(node.l, vars);
  const rv = evalNode(node.r, vars);
  return binary(node.op, lv, rv);
}

function collectNames(node: Node, out: Set<string>): void {
  if (node.k === 'name') {
    out.add(node.parts.join('.'));
  } else if (node.k === 'un') {
    collectNames(node.a, out);
  } else if (node.k === 'bin') {
    collectNames(node.l, out);
    collectNames(node.r, out);
  }
}

export function evaluate(text: string, vars: Vars): Value {
  const ast = parseText(text);
  return evalNode(ast, vars);
}

export function names(text: string): string[] {
  const ast = parseText(text);
  const out = new Set<string>();
  collectNames(ast, out);
  return Array.from(out).sort();
}
