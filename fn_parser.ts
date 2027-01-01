import { tokenize, SyntaxFault } from './fn_lexer';
import type { Token } from './fn_lexer';

export type Expr =
  | { tag: 'int'; value: number }
  | { tag: 'bool'; value: boolean }
  | { tag: 'str'; value: string }
  | { tag: 'list'; items: Expr[] }
  | { tag: 'var'; name: string }
  | { tag: 'fn'; param: string; body: Expr }
  | { tag: 'let'; name: string; bound: Expr; body: Expr }
  | { tag: 'letrec'; name: string; param: string; fnBody: Expr; body: Expr }
  | { tag: 'if'; cond: Expr; then: Expr; els: Expr }
  | { tag: 'app'; fn: Expr; arg: Expr }
  | { tag: 'bin'; op: string; left: Expr; right: Expr };

const ATOM_KEYWORDS: string[] = ['true', 'false', 'fn', 'let', 'if'];

class Parser {
  private readonly toks: Token[];
  private pos: number;

  constructor(toks: Token[]) {
    this.toks = toks;
    this.pos = 0;
  }

  parseProgram(): Expr {
    if (this.toks.length === 0) {
      throw new SyntaxFault('bos program', 1, 1);
    }
    const e = this.parseExpr();
    if (this.pos < this.toks.length) {
      throw this.error('fazla girdi');
    }
    return e;
  }

  private error(msg: string): SyntaxFault {
    const cur: Token | undefined = this.toks[this.pos];
    const last: Token | undefined = this.toks[this.toks.length - 1];
    const at = cur ?? last;
    if (at === undefined) {
      return new SyntaxFault(msg, 1, 1);
    }
    return new SyntaxFault(msg, at.line, at.column);
  }

  private peek(): Token | undefined {
    const t: Token | undefined = this.toks[this.pos];
    return t;
  }

  private isOp(text: string): boolean {
    const t = this.peek();
    return t !== undefined && t.kind === 'op' && t.text === text;
  }

  private isKw(text: string): boolean {
    const t = this.peek();
    return t !== undefined && t.kind === 'kw' && t.text === text;
  }

  private expectOp(text: string): void {
    if (!this.isOp(text)) {
      throw this.error('beklenen: ' + text);
    }
    this.pos += 1;
  }

  private expectKw(text: string): void {
    if (!this.isKw(text)) {
      throw this.error('beklenen anahtar sozcuk: ' + text);
    }
    this.pos += 1;
  }

  private expectIdent(): string {
    const t = this.peek();
    if (t === undefined || t.kind !== 'ident') {
      throw this.error('ad bekleniyordu');
    }
    this.pos += 1;
    return t.text;
  }

  parseExpr(): Expr {
    return this.parseOr();
  }

  private parseLeftAssoc(ops: string[], next: () => Expr): Expr {
    let left = next();
    for (;;) {
      const t = this.peek();
      if (t === undefined || t.kind !== 'op' || !ops.includes(t.text)) {
        return left;
      }
      this.pos += 1;
      const right = next();
      left = { tag: 'bin', op: t.text, left, right };
    }
  }

  private parseOr(): Expr {
    return this.parseLeftAssoc(['||'], () => this.parseAnd());
  }

  private parseAnd(): Expr {
    return this.parseLeftAssoc(['&&'], () => this.parseCmp());
  }

  private parseCmp(): Expr {
    const left = this.parseCons();
    const t = this.peek();
    if (t === undefined || t.kind !== 'op' || (t.text !== '==' && t.text !== '<')) {
      return left;
    }
    this.pos += 1;
    const right = this.parseCons();
    const u = this.peek();
    if (u !== undefined && u.kind === 'op' && (u.text === '==' || u.text === '<')) {
      throw this.error('karsilastirma birlesmez');
    }
    return { tag: 'bin', op: t.text, left, right };
  }

  private parseCons(): Expr {
    const left = this.parseAdd();
    if (this.isOp('::')) {
      this.pos += 1;
      const right = this.parseCons();
      return { tag: 'bin', op: '::', left, right };
    }
    return left;
  }

  private parseAdd(): Expr {
    return this.parseLeftAssoc(['+', '-', '++'], () => this.parseMul());
  }

  private parseMul(): Expr {
    return this.parseLeftAssoc(['*', '/'], () => this.parseApp());
  }

  private startsAtom(): boolean {
    const t = this.peek();
    if (t === undefined) {
      return false;
    }
    if (t.kind === 'int' || t.kind === 'str' || t.kind === 'ident') {
      return true;
    }
    if (t.kind === 'kw') {
      return ATOM_KEYWORDS.includes(t.text);
    }
    return t.kind === 'op' && (t.text === '(' || t.text === '[');
  }

  private parseApp(): Expr {
    let f = this.parseAtom();
    while (this.startsAtom()) {
      const arg = this.parseAtom();
      f = { tag: 'app', fn: f, arg };
    }
    return f;
  }

  private parseAtom(): Expr {
    const t = this.peek();
    if (t === undefined) {
      throw this.error('ifade bekleniyordu');
    }
    if (t.kind === 'int') {
      this.pos += 1;
      return { tag: 'int', value: Number(t.text) };
    }
    if (t.kind === 'str') {
      this.pos += 1;
      return { tag: 'str', value: t.text };
    }
    if (t.kind === 'ident') {
      this.pos += 1;
      return { tag: 'var', name: t.text };
    }
    if (t.kind === 'kw') {
      if (t.text === 'true' || t.text === 'false') {
        this.pos += 1;
        return { tag: 'bool', value: t.text === 'true' };
      }
      if (t.text === 'fn') {
        this.pos += 1;
        const param = this.expectIdent();
        this.expectOp('=>');
        const body = this.parseExpr();
        return { tag: 'fn', param, body };
      }
      if (t.text === 'let') {
        this.pos += 1;
        if (this.isKw('rec')) {
          this.pos += 1;
          const recName = this.expectIdent();
          this.expectOp('=');
          this.expectKw('fn');
          const recParam = this.expectIdent();
          this.expectOp('=>');
          const fnBody = this.parseExpr();
          this.expectKw('in');
          const recBody = this.parseExpr();
          return { tag: 'letrec', name: recName, param: recParam, fnBody, body: recBody };
        }
        const name = this.expectIdent();
        this.expectOp('=');
        const bound = this.parseExpr();
        this.expectKw('in');
        const body = this.parseExpr();
        return { tag: 'let', name, bound, body };
      }
      if (t.text === 'if') {
        this.pos += 1;
        const cond = this.parseExpr();
        this.expectKw('then');
        const thenE = this.parseExpr();
        this.expectKw('else');
        const elsE = this.parseExpr();
        return { tag: 'if', cond, then: thenE, els: elsE };
      }
    }
    if (t.kind === 'op' && t.text === '(') {
      this.pos += 1;
      const inner = this.parseExpr();
      this.expectOp(')');
      return inner;
    }
    if (t.kind === 'op' && t.text === '[') {
      this.pos += 1;
      const items: Expr[] = [];
      if (this.isOp(']')) {
        this.pos += 1;
        return { tag: 'list', items };
      }
      for (;;) {
        items.push(this.parseExpr());
        if (this.isOp(',')) {
          this.pos += 1;
          continue;
        }
        this.expectOp(']');
        break;
      }
      return { tag: 'list', items };
    }
    throw this.error('ifade bekleniyordu');
  }
}

export function parse(source: string): Expr {
  const toks = tokenize(source);
  const parser = new Parser(toks);
  return parser.parseProgram();
}
