import { parse } from './rx_syntax';
import { compile } from './rx_program';
import type { Program } from './rx_program';
import { run } from './rx_match';
import type { Match } from './rx_match';
import { expand } from './rx_replace';

export class Pattern {
  private readonly program: Program;

  constructor(source: string) {
    this.program = compile(parse(source));
  }

  test(text: string): boolean {
    return run(this.program, text, 0) !== null;
  }

  exec(text: string, from?: number): Match | null {
    const start = from === undefined ? 0 : from;
    if (!Number.isInteger(start) || start < 0 || start > text.length) {
      throw new RangeError('start index out of range');
    }
    return run(this.program, text, start);
  }

  findAll(text: string): Match[] {
    const out: Match[] = [];
    let pos = 0;
    while (pos <= text.length) {
      const m = run(this.program, text, pos);
      if (m === null) break;
      out.push(m);
      pos = m.end === m.index ? m.end + 1 : m.end;
    }
    return out;
  }

  replace(text: string, by: string | ((m: Match) => string)): string {
    const ms = this.findAll(text);
    let out = '';
    let last = 0;
    for (const m of ms) {
      out += text.slice(last, m.index);
      out += typeof by === 'string' ? expand(by, m) : by(m);
      last = m.end;
    }
    return out + text.slice(last);
  }

  split(text: string): string[] {
    const ms = this.findAll(text);
    const parts: string[] = [];
    let last = 0;
    for (const m of ms) {
      if (m.end === m.index) continue;
      parts.push(text.slice(last, m.index));
      last = m.end;
    }
    parts.push(text.slice(last));
    return parts;
  }
}
