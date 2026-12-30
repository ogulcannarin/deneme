import type { Expr } from './fn_parser';

export class TypeFault extends Error {
  constructor(message: string) {
    super(message);
  }
}

interface TVar {
  k: 'var';
  id: number;
  ref: Ty | null;
}

type Ty =
  | { k: 'con'; name: string }
  | { k: 'list'; elem: Ty }
  | { k: 'fun'; from: Ty; to: Ty }
  | TVar;

interface Scheme {
  gen: TVar[];
  type: Ty;
}

interface Binding {
  name: string;
  scheme: Scheme;
  next: Binding | null;
}

type Env = Binding | null;

interface Ctx {
  eqs: Ty[];
}

const INT: Ty = { k: 'con', name: 'Int' };
const BOOL: Ty = { k: 'con', name: 'Bool' };
const STR: Ty = { k: 'con', name: 'String' };

let counter = 0;

function fresh(): TVar {
  counter += 1;
  return { k: 'var', id: counter, ref: null };
}

function prune(t: Ty): Ty {
  let cur: Ty = t;
  for (;;) {
    const r = cur.k === 'var' ? cur.ref : null;
    if (r === null) {
      return cur;
    }
    cur = r;
  }
}

function occurs(v: TVar, t: Ty): boolean {
  const p = prune(t);
  if (p.k === 'var') {
    return p === v;
  }
  if (p.k === 'list') {
    return occurs(v, p.elem);
  }
  if (p.k === 'fun') {
    return occurs(v, p.from) || occurs(v, p.to);
  }
  return false;
}

function unify(a: Ty, b: Ty): void {
  const x = prune(a);
  const y = prune(b);
  if (x === y) {
    return;
  }
  if (x.k === 'var') {
    if (occurs(x, y)) {
      throw new TypeFault('sonsuz tur');
    }
    x.ref = y;
    return;
  }
  if (y.k === 'var') {
    if (occurs(y, x)) {
      throw new TypeFault('sonsuz tur');
    }
    y.ref = x;
    return;
  }
  if (x.k === 'con' && y.k === 'con' && x.name === y.name) {
    return;
  }
  if (x.k === 'list' && y.k === 'list') {
    unify(x.elem, y.elem);
    return;
  }
  if (x.k === 'fun' && y.k === 'fun') {
    unify(x.from, y.from);
    unify(x.to, y.to);
    return;
  }
  throw new TypeFault('tur uyusmazligi');
}

function arrow(from: Ty, to: Ty): Ty {
  return { k: 'fun', from, to };
}

function listOf(elem: Ty): Ty {
  return { k: 'list', elem };
}

function mono(t: Ty): Scheme {
  return { gen: [], type: t };
}

function bind(env: Env, name: string, scheme: Scheme): Env {
  return { name, scheme, next: env };
}

function lookup(env: Env, name: string): Scheme | null {
  let cur: Env = env;
  while (cur !== null) {
    if (cur.name === name) {
      return cur.scheme;
    }
    cur = cur.next;
  }
  return null;
}

function instantiate(s: Scheme): Ty {
  if (s.gen.length === 0) {
    return s.type;
  }
  const map = new Map<TVar, Ty>();
  for (const g of s.gen) {
    map.set(g, fresh());
  }
  const copy = (t: Ty): Ty => {
    const p = prune(t);
    if (p.k === 'con') {
      return p;
    }
    if (p.k === 'var') {
      const r = map.get(p);
      return r === undefined ? p : r;
    }
    if (p.k === 'list') {
      return { k: 'list', elem: copy(p.elem) };
    }
    return { k: 'fun', from: copy(p.from), to: copy(p.to) };
  };
  return copy(s.type);
}

function freeVars(t: Ty, acc: Set<TVar>): void {
  const p = prune(t);
  if (p.k === 'var') {
    acc.add(p);
  } else if (p.k === 'list') {
    freeVars(p.elem, acc);
  } else if (p.k === 'fun') {
    freeVars(p.from, acc);
    freeVars(p.to, acc);
  }
}

function envFreeVars(env: Env): Set<TVar> {
  const result = new Set<TVar>();
  let cur: Env = env;
  while (cur !== null) {
    const inner = new Set<TVar>();
    freeVars(cur.scheme.type, inner);
    const bound = new Set<TVar>(cur.scheme.gen);
    for (const v of inner) {
      if (!bound.has(v)) {
        result.add(v);
      }
    }
    cur = cur.next;
  }
  return result;
}

function generalize(t: Ty, env: Env): Scheme {
  const fv = new Set<TVar>();
  freeVars(t, fv);
  const envFv = envFreeVars(env);
  const gen: TVar[] = [];
  for (const v of fv) {
    if (!envFv.has(v)) {
      gen.push(v);
    }
  }
  return { gen, type: t };
}

function poly(f: (a: TVar) => Ty): Scheme {
  const a = fresh();
  return { gen: [a], type: f(a) };
}

function builtinEnv(): Env {
  const entries: Array<[string, Scheme]> = [
    ['head', poly((a) => arrow(listOf(a), a))],
    ['tail', poly((a) => arrow(listOf(a), listOf(a)))],
    ['isEmpty', poly((a) => arrow(listOf(a), BOOL))],
    ['length', poly((a) => arrow(listOf(a), INT))],
    ['show', mono(arrow(INT, STR))],
  ];
  let env: Env = null;
  for (const [name, scheme] of entries) {
    env = bind(env, name, scheme);
  }
  return env;
}

function infer(e: Expr, env: Env, ctx: Ctx): Ty {
  if (e.tag === 'int') {
    return INT;
  }
  if (e.tag === 'bool') {
    return BOOL;
  }
  if (e.tag === 'str') {
    return STR;
  }
  if (e.tag === 'list') {
    const elem = fresh();
    for (const item of e.items) {
      unify(elem, infer(item, env, ctx));
    }
    return listOf(elem);
  }
  if (e.tag === 'var') {
    const s = lookup(env, e.name);
    if (s === null) {
      throw new TypeFault('tanimsiz ad: ' + e.name);
    }
    return instantiate(s);
  }
  if (e.tag === 'fn') {
    const p = fresh();
    const bt = infer(e.body, bind(env, e.param, mono(p)), ctx);
    return arrow(p, bt);
  }
  if (e.tag === 'let') {
    const bt = infer(e.bound, env, ctx);
    return infer(e.body, bind(env, e.name, generalize(bt, env)), ctx);
  }
  if (e.tag === 'letrec') {
    const f = fresh();
    const q = fresh();
    const bodyEnv = bind(bind(env, e.name, mono(f)), e.param, mono(q));
    const bt = infer(e.fnBody, bodyEnv, ctx);
    unify(f, arrow(q, bt));
    return infer(e.body, bind(env, e.name, generalize(f, env)), ctx);
  }
  if (e.tag === 'if') {
    unify(infer(e.cond, env, ctx), BOOL);
    const t1 = infer(e.then, env, ctx);
    unify(t1, infer(e.els, env, ctx));
    return t1;
  }
  if (e.tag === 'app') {
    const ft = infer(e.fn, env, ctx);
    const at = infer(e.arg, env, ctx);
    const r = fresh();
    unify(ft, arrow(at, r));
    return r;
  }
  const lt = infer(e.left, env, ctx);
  const rt = infer(e.right, env, ctx);
  const op = e.op;
  if (op === '+' || op === '-' || op === '*' || op === '/') {
    unify(lt, INT);
    unify(rt, INT);
    return INT;
  }
  if (op === '++') {
    unify(lt, STR);
    unify(rt, STR);
    return STR;
  }
  if (op === '<') {
    unify(lt, INT);
    unify(rt, INT);
    return BOOL;
  }
  if (op === '&&' || op === '||') {
    unify(lt, BOOL);
    unify(rt, BOOL);
    return BOOL;
  }
  if (op === '==') {
    unify(lt, rt);
    ctx.eqs.push(lt);
    return BOOL;
  }
  if (op === '::') {
    unify(rt, listOf(lt));
    return rt;
  }
  throw new TypeFault('bilinmeyen islec: ' + op);
}

function hasFun(t: Ty): boolean {
  const p = prune(t);
  if (p.k === 'fun') {
    return true;
  }
  if (p.k === 'list') {
    return hasFun(p.elem);
  }
  return false;
}

function varName(index: number): string {
  const letter = String.fromCharCode(97 + (index % 26));
  const round = Math.floor(index / 26);
  return round === 0 ? letter : letter + String(round);
}

function printType(t: Ty): string {
  const names = new Map<TVar, string>();
  const show = (x: Ty): string => {
    const p = prune(x);
    if (p.k === 'con') {
      return p.name;
    }
    if (p.k === 'var') {
      let nm = names.get(p);
      if (nm === undefined) {
        nm = varName(names.size);
        names.set(p, nm);
      }
      return nm;
    }
    if (p.k === 'list') {
      const inner = show(p.elem);
      const pe = prune(p.elem);
      const wrap = pe.k === 'fun' || pe.k === 'list';
      return 'List ' + (wrap ? '(' + inner + ')' : inner);
    }
    const left = show(p.from);
    const lhs = prune(p.from).k === 'fun' ? '(' + left + ')' : left;
    return lhs + ' -> ' + show(p.to);
  };
  return show(t);
}

export function typeOf(expr: Expr): string {
  const ctx: Ctx = { eqs: [] };
  const t = infer(expr, builtinEnv(), ctx);
  for (const et of ctx.eqs) {
    if (hasFun(et)) {
      throw new TypeFault('== fonksiyonlara uygulanamaz');
    }
  }
  return printType(t);
}
