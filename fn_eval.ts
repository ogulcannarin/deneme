import type { Expr } from './fn_parser';

export class RunFault extends Error {
  constructor(message: string) {
    super(message);
  }
}

export interface EnvNode {
  name: string;
  value: Value;
  next: Env;
}

export type Env = EnvNode | null;

export type Value =
  | { kind: 'int'; value: number }
  | { kind: 'bool'; value: boolean }
  | { kind: 'str'; value: string }
  | { kind: 'list'; items: Value[] }
  | { kind: 'fn'; param: string; body: Expr; env: Env; self: string | null }
  | { kind: 'builtin'; name: string };

type Frame =
  | { t: 'let'; name: string; body: Expr; env: Env }
  | { t: 'if'; then: Expr; els: Expr; env: Env }
  | { t: 'and'; right: Expr; env: Env }
  | { t: 'or'; right: Expr; env: Env }
  | { t: 'bin'; op: string; right: Expr; env: Env }
  | { t: 'bin2'; op: string; left: Value }
  | { t: 'appFn'; arg: Expr; env: Env }
  | { t: 'appArg'; fnVal: Value }
  | { t: 'list'; items: Expr[]; idx: number; vals: Value[]; env: Env };

const BUILTIN_NAMES: ReadonlySet<string> = new Set(['head', 'tail', 'isEmpty', 'length', 'show']);

const BS = String.fromCharCode(92);
const DQ = String.fromCharCode(34);
const NL = String.fromCharCode(10);

function asInt(v: Value): number {
  if (v.kind !== 'int') {
    throw new RunFault('tam sayi bekleniyordu');
  }
  return v.value;
}

function asBool(v: Value): boolean {
  if (v.kind !== 'bool') {
    throw new RunFault('mantiksal deger bekleniyordu');
  }
  return v.value;
}

function asStr(v: Value): string {
  if (v.kind !== 'str') {
    throw new RunFault('metin bekleniyordu');
  }
  return v.value;
}

function valuesEqual(a: Value, b: Value): boolean {
  if (a.kind === 'int') {
    return b.kind === 'int' && a.value === b.value;
  }
  if (a.kind === 'bool') {
    return b.kind === 'bool' && a.value === b.value;
  }
  if (a.kind === 'str') {
    return b.kind === 'str' && a.value === b.value;
  }
  if (a.kind === 'list') {
    if (b.kind !== 'list' || a.items.length !== b.items.length) {
      return false;
    }
    for (let i = 0; i < a.items.length; i += 1) {
      if (!valuesEqual(a.items[i], b.items[i])) {
        return false;
      }
    }
    return true;
  }
  throw new RunFault('islevler karsilastirilamaz');
}

function binop(op: string, a: Value, b: Value): Value {
  if (op === '+') {
    return { kind: 'int', value: asInt(a) + asInt(b) };
  }
  if (op === '-') {
    return { kind: 'int', value: asInt(a) - asInt(b) };
  }
  if (op === '*') {
    return { kind: 'int', value: asInt(a) * asInt(b) };
  }
  if (op === '/') {
    const n = asInt(a);
    const d = asInt(b);
    if (d === 0) {
      throw new RunFault('sifira bolme');
    }
    return { kind: 'int', value: Math.trunc(n / d) };
  }
  if (op === '<') {
    return { kind: 'bool', value: asInt(a) < asInt(b) };
  }
  if (op === '==') {
    return { kind: 'bool', value: valuesEqual(a, b) };
  }
  if (op === '++') {
    return { kind: 'str', value: asStr(a) + asStr(b) };
  }
  if (op === '::') {
    if (b.kind !== 'list') {
      throw new RunFault('liste bekleniyordu');
    }
    return { kind: 'list', items: [a, ...b.items] };
  }
  throw new RunFault('bilinmeyen islec: ' + op);
}

function lookupVar(env: Env, name: string): Value {
  let cur: Env = env;
  while (cur !== null) {
    if (cur.name === name) {
      return cur.value;
    }
    cur = cur.next;
  }
  if (BUILTIN_NAMES.has(name)) {
    return { kind: 'builtin', name };
  }
  throw new RunFault('tanimsiz ad: ' + name);
}

function callBuiltin(name: string, arg: Value): Value {
  if (name === 'head') {
    if (arg.kind !== 'list') {
      throw new RunFault('liste bekleniyordu');
    }
    if (arg.items.length === 0) {
      throw new RunFault('bos listede head');
    }
    return arg.items[0];
  }
  if (name === 'tail') {
    if (arg.kind !== 'list') {
      throw new RunFault('liste bekleniyordu');
    }
    if (arg.items.length === 0) {
      throw new RunFault('bos listede tail');
    }
    return { kind: 'list', items: arg.items.slice(1) };
  }
  if (name === 'isEmpty') {
    if (arg.kind !== 'list') {
      throw new RunFault('liste bekleniyordu');
    }
    return { kind: 'bool', value: arg.items.length === 0 };
  }
  if (name === 'length') {
    if (arg.kind !== 'list') {
      throw new RunFault('liste bekleniyordu');
    }
    return { kind: 'int', value: arg.items.length };
  }
  if (name === 'show') {
    return { kind: 'str', value: String(asInt(arg)) };
  }
  throw new RunFault('bilinmeyen yerlesik: ' + name);
}

export function evaluate(expr: Expr, maxSteps: number = 1000000): Value {
  const stack: Frame[] = [];
  let steps = 0;
  let e: Expr | null = expr;
  let env: Env = null;
  let v: Value = { kind: 'int', value: 0 };
  for (;;) {
    if (e !== null) {
      const cur: Expr = e;
      e = null;
      switch (cur.tag) {
        case 'int':
          v = { kind: 'int', value: cur.value };
          break;
        case 'bool':
          v = { kind: 'bool', value: cur.value };
          break;
        case 'str':
          v = { kind: 'str', value: cur.value };
          break;
        case 'list':
          if (cur.items.length === 0) {
            v = { kind: 'list', items: [] };
            break;
          }
          stack.push({ t: 'list', items: cur.items, idx: 0, vals: [], env });
          e = cur.items[0];
          break;
        case 'var':
          v = lookupVar(env, cur.name);
          break;
        case 'fn':
          v = { kind: 'fn', param: cur.param, body: cur.body, env, self: null };
          break;
        case 'let':
          stack.push({ t: 'let', name: cur.name, body: cur.body, env });
          e = cur.bound;
          break;
        case 'letrec': {
          const clo: Value = { kind: 'fn', param: cur.param, body: cur.fnBody, env, self: cur.name };
          env = { name: cur.name, value: clo, next: env };
          e = cur.body;
          break;
        }
        case 'if':
          stack.push({ t: 'if', then: cur.then, els: cur.els, env });
          e = cur.cond;
          break;
        case 'app':
          stack.push({ t: 'appFn', arg: cur.arg, env });
          e = cur.fn;
          break;
        case 'bin':
          if (cur.op === '&&') {
            stack.push({ t: 'and', right: cur.right, env });
          } else if (cur.op === '||') {
            stack.push({ t: 'or', right: cur.right, env });
          } else {
            stack.push({ t: 'bin', op: cur.op, right: cur.right, env });
          }
          e = cur.left;
          break;
      }
    } else {
      const f = stack.pop();
      if (f === undefined) {
        return v;
      }
      switch (f.t) {
        case 'let':
          env = { name: f.name, value: v, next: f.env };
          e = f.body;
          break;
        case 'if': {
          const c = asBool(v);
          env = f.env;
          e = c ? f.then : f.els;
          break;
        }
        case 'and': {
          const c = asBool(v);
          if (c) {
            env = f.env;
            e = f.right;
          }
          break;
        }
        case 'or': {
          const c = asBool(v);
          if (!c) {
            env = f.env;
            e = f.right;
          }
          break;
        }
        case 'bin':
          stack.push({ t: 'bin2', op: f.op, left: v });
          env = f.env;
          e = f.right;
          break;
        case 'bin2':
          v = binop(f.op, f.left, v);
          break;
        case 'appFn':
          stack.push({ t: 'appArg', fnVal: v });
          env = f.env;
          e = f.arg;
          break;
        case 'appArg': {
          const fv = f.fnVal;
          const arg = v;
          if (fv.kind === 'builtin') {
            v = callBuiltin(fv.name, arg);
          } else if (fv.kind === 'fn') {
            steps += 1;
            if (steps > maxSteps) {
              throw new RunFault('adim siniri asildi');
            }
            let base: Env = fv.env;
            if (fv.self !== null) {
              base = { name: fv.self, value: fv, next: base };
            }
            env = { name: fv.param, value: arg, next: base };
            e = fv.body;
          } else {
            throw new RunFault('fonksiyon degil');
          }
          break;
        }
        case 'list': {
          f.vals.push(v);
          f.idx += 1;
          if (f.idx < f.items.length) {
            stack.push(f);
            env = f.env;
            e = f.items[f.idx];
          } else {
            v = { kind: 'list', items: f.vals };
          }
          break;
        }
      }
    }
  }
}

function splitJoin(s: string, from: string, to: string): string {
  return s.split(from).join(to);
}

export function format(v: Value): string {
  if (v.kind === 'int') {
    return String(v.value);
  }
  if (v.kind === 'bool') {
    return v.value ? 'true' : 'false';
  }
  if (v.kind === 'str') {
    let s = splitJoin(v.value, BS, BS + BS);
    s = splitJoin(s, DQ, BS + DQ);
    s = splitJoin(s, NL, BS + 'n');
    return DQ + s + DQ;
  }
  if (v.kind === 'list') {
    return '[' + v.items.map((x) => format(x)).join(', ') + ']';
  }
  return '<fn>';
}
