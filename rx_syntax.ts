export type CharTest = (c: number) => boolean;
export type AssertKind = 'bol' | 'eol' | 'wb' | 'nwb';
export type Node =
  | { kind: 'char'; test: CharTest }
  | { kind: 'assert'; which: AssertKind }
  | { kind: 'group'; index: number | null; name: string | null; body: Node }
  | { kind: 'alt'; alts: Node[] }
  | { kind: 'seq'; items: Node[] }
  | { kind: 'rep'; body: Node; min: number; max: number | null; lazy: boolean };

export class PatternError extends Error {
  position: number;
  constructor(message: string, position: number) {
    super(message);
    this.name = 'PatternError';
    this.position = position;
  }
}

const MAX_COUNT = 1000;

interface Atom { node: Node; quantifiable: boolean }
interface Quant { min: number; max: number | null }
interface Brace { min: number; max: number | null; end: number }

function isDigitCode(c: number): boolean {
  return c >= 48 && c <= 57;
}

function isWordCode(c: number): boolean {
  return isDigitCode(c) || (c >= 65 && c <= 90) || (c >= 97 && c <= 122) || c === 95;
}

function isSpaceCode(c: number): boolean {
  return c === 32 || (c >= 9 && c <= 13);
}

function isPunctCode(c: number): boolean {
  return (c >= 33 && c <= 47) || (c >= 58 && c <= 64) || (c >= 91 && c <= 96) || (c >= 123 && c <= 126);
}

function notDigit(c: number): boolean { return !isDigitCode(c); }
function notWord(c: number): boolean { return !isWordCode(c); }
function notSpace(c: number): boolean { return !isSpaceCode(c); }
function notNewline(c: number): boolean { return c !== 10; }

function charNode(test: CharTest): Node {
  return { kind: 'char', test };
}

function literalTest(code: number): CharTest {
  return (c: number): boolean => c === code;
}

function classEscape(e: string): CharTest | null {
  if (e === 'd') return isDigitCode;
  if (e === 'D') return notDigit;
  if (e === 'w') return isWordCode;
  if (e === 'W') return notWord;
  if (e === 's') return isSpaceCode;
  if (e === 'S') return notSpace;
  return null;
}

function simpleEscape(e: string): number {
  if (e === 't') return 9;
  if (e === 'n') return 10;
  if (e === 'r') return 13;
  if (e.length !== 1) return -1;
  const c = e.charCodeAt(0);
  return isPunctCode(c) ? c : -1;
}

class Parser {
  private readonly src: string;
  private pos: number;
  private groupCount: number;
  private readonly names: string[];

  constructor(src: string) {
    this.src = src;
    this.pos = 0;
    this.groupCount = 0;
    this.names = [];
  }

  private error(message: string, at: number): PatternError {
    const p = at < 0 ? 0 : at > this.src.length ? this.src.length : at;
    return new PatternError(message, p);
  }

  private peek(): string {
    return this.pos < this.src.length ? this.src.charAt(this.pos) : '';
  }

  parseTop(): Node {
    const node = this.parseAlt();
    if (this.pos < this.src.length) {
      throw this.error('unmatched closing parenthesis', this.pos);
    }
    return node;
  }

  private parseAlt(): Node {
    const alts: Node[] = [this.parseSeq()];
    while (this.peek() === '|') {
      this.pos++;
      alts.push(this.parseSeq());
    }
    if (alts.length === 1) return alts[0];
    return { kind: 'alt', alts };
  }

  private parseSeq(): Node {
    const items: Node[] = [];
    while (this.pos < this.src.length) {
      const c = this.peek();
      if (c === '|' || c === ')') break;
      items.push(this.parseQuantified());
    }
    if (items.length === 1) return items[0];
    return { kind: 'seq', items };
  }

  private parseQuantified(): Node {
    const atom = this.parseAtom();
    const qAt = this.pos;
    const q = this.readQuantifier();
    if (q === null) return atom.node;
    if (!atom.quantifiable) throw this.error('nothing to repeat', qAt);
    let lazy = false;
    if (this.peek() === '?') {
      this.pos++;
      lazy = true;
    }
    return { kind: 'rep', body: atom.node, min: q.min, max: q.max, lazy };
  }

  private readQuantifier(): Quant | null {
    const c = this.peek();
    if (c === '*') {
      this.pos++;
      return { min: 0, max: null };
    }
    if (c === '+') {
      this.pos++;
      return { min: 1, max: null };
    }
    if (c === '?') {
      this.pos++;
      return { min: 0, max: 1 };
    }
    if (c === '{') {
      const at = this.pos;
      const b = this.scanBrace(at);
      if (b === null) return null;
      if (b.min > MAX_COUNT || (b.max !== null && b.max > MAX_COUNT)) {
        throw this.error('repeat count too large', at);
      }
      if (b.max !== null && b.min > b.max) {
        throw this.error('repeat minimum exceeds maximum', at);
      }
      this.pos = b.end;
      return { min: b.min, max: b.max };
    }
    return null;
  }

  private scanBrace(at: number): Brace | null {
    const s = this.src;
    let i = at + 1;
    const d1 = i;
    while (i < s.length && isDigitCode(s.charCodeAt(i))) i++;
    if (i === d1) return null;
    const min = Number(s.slice(d1, i));
    let max: number | null = min;
    if (s.charAt(i) === ',') {
      i++;
      const d2 = i;
      while (i < s.length && isDigitCode(s.charCodeAt(i))) i++;
      max = i === d2 ? null : Number(s.slice(d2, i));
    }
    if (s.charAt(i) !== '}') return null;
    return { min, max, end: i + 1 };
  }

  private parseAtom(): Atom {
    const at = this.pos;
    const c = this.peek();
    if (c === '(') return { node: this.parseGroup(), quantifiable: true };
    if (c === '[') return { node: this.parseClass(), quantifiable: true };
    if (c === '.') {
      this.pos++;
      return { node: charNode(notNewline), quantifiable: true };
    }
    if (c === '^') {
      this.pos++;
      return { node: { kind: 'assert', which: 'bol' }, quantifiable: false };
    }
    if (c === '$') {
      this.pos++;
      return { node: { kind: 'assert', which: 'eol' }, quantifiable: false };
    }
    if (c === '\\') return this.parseEscape();
    if (c === '*' || c === '+' || c === '?') {
      throw this.error('nothing to repeat', at);
    }
    if (c === '{' && this.scanBrace(at) !== null) {
      throw this.error('nothing to repeat', at);
    }
    this.pos++;
    return { node: charNode(literalTest(c.charCodeAt(0))), quantifiable: true };
  }

  private parseEscape(): Atom {
    const at = this.pos;
    if (at + 1 >= this.src.length) throw this.error('trailing backslash', at);
    const e = this.src.charAt(at + 1);
    this.pos += 2;
    const cls = classEscape(e);
    if (cls !== null) return { node: charNode(cls), quantifiable: true };
    if (e === 'b') return { node: { kind: 'assert', which: 'wb' }, quantifiable: false };
    if (e === 'B') return { node: { kind: 'assert', which: 'nwb' }, quantifiable: false };
    const v = simpleEscape(e);
    if (v < 0) throw this.error('unknown escape', at);
    return { node: charNode(literalTest(v)), quantifiable: true };
  }

  private parseGroup(): Node {
    const open = this.pos;
    this.pos++;
    let index: number | null = null;
    let name: string | null = null;
    if (this.peek() === '?') {
      const k = this.src.charAt(this.pos + 1);
      if (k === ':') {
        this.pos += 2;
      } else if (k === '<') {
        const close = this.src.indexOf('>', this.pos + 2);
        if (close < 0) throw this.error('unclosed group name', open);
        const nm = this.src.slice(this.pos + 2, close);
        if (nm.length === 0 || nm.charAt(0) === '=' || nm.charAt(0) === '!') {
          throw this.error('invalid group name', open);
        }
        if (this.names.indexOf(nm) >= 0) throw this.error('duplicate group name', open);
        this.names.push(nm);
        name = nm;
        this.groupCount++;
        index = this.groupCount;
        this.pos = close + 1;
      } else {
        throw this.error('unsupported group syntax', this.pos);
      }
    } else {
      this.groupCount++;
      index = this.groupCount;
    }
    const body = this.parseAlt();
    if (this.peek() !== ')') throw this.error('unclosed group', open);
    this.pos++;
    return { kind: 'group', index, name, body };
  }

  private parseClass(): Node {
    const open = this.pos;
    this.pos++;
    let negate = false;
    if (this.peek() === '^') {
      negate = true;
      this.pos++;
    }
    const ranges: number[][] = [];
    const preds: CharTest[] = [];
    let count = 0;
    for (;;) {
      if (this.pos >= this.src.length) throw this.error('unclosed character class', open);
      const c = this.peek();
      if (c === ']') {
        if (count === 0) throw this.error('empty character class', open);
        this.pos++;
        break;
      }
      count++;
      if (c === '\\') {
        const at = this.pos;
        if (at + 1 >= this.src.length) throw this.error('trailing backslash', at);
        const e = this.src.charAt(at + 1);
        const cls = classEscape(e);
        if (cls !== null) {
          preds.push(cls);
          this.pos += 2;
          continue;
        }
        const v = simpleEscape(e);
        if (v < 0) throw this.error('unknown escape', at);
        this.pos += 2;
        this.classItem(v, ranges);
      } else {
        this.pos++;
        this.classItem(c.charCodeAt(0), ranges);
      }
    }
    const test: CharTest = (c: number): boolean => {
      let hit = false;
      for (const r of ranges) {
        if (c >= r[0] && c <= r[1]) {
          hit = true;
          break;
        }
      }
      if (!hit) {
        for (const p of preds) {
          if (p(c)) {
            hit = true;
            break;
          }
        }
      }
      return negate ? !hit : hit;
    };
    return { kind: 'char', test };
  }

  private classItem(lo: number, ranges: number[][]): void {
    if (this.peek() === '-' && this.pos + 1 < this.src.length && this.src.charAt(this.pos + 1) !== ']') {
      const dashAt = this.pos;
      this.pos++;
      let hi: number;
      const hc = this.peek();
      if (hc === '\\') {
        if (this.pos + 1 >= this.src.length) throw this.error('trailing backslash', this.pos);
        const v = simpleEscape(this.src.charAt(this.pos + 1));
        if (v < 0) throw this.error('invalid range end', dashAt);
        hi = v;
        this.pos += 2;
      } else {
        hi = hc.charCodeAt(0);
        this.pos++;
      }
      if (hi < lo) throw this.error('reversed range', dashAt);
      ranges.push([lo, hi]);
    } else {
      ranges.push([lo, lo]);
    }
  }
}

export function parse(source: string): Node {
  return new Parser(source).parseTop();
}
