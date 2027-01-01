export interface Token {
  kind: string;
  text: string;
  line: number;
  column: number;
}

export class SyntaxFault extends Error {
  readonly line: number;
  readonly column: number;

  constructor(message: string, line: number, column: number) {
    super(message);
    this.line = line;
    this.column = column;
  }
}

const BS = String.fromCharCode(92);
const DQ = String.fromCharCode(34);
const NL = String.fromCharCode(10);
const TAB = String.fromCharCode(9);
const CR = String.fromCharCode(13);

const KEYWORDS: ReadonlySet<string> = new Set([
  'let', 'rec', 'in', 'if', 'then', 'else', 'fn', 'true', 'false',
]);

const SYMBOLS: string[] = [
  '++', '::', '==', '&&', '||', '=>',
  '+', '-', '*', '/', '<', '(', ')', '[', ']', ',', '=',
];

const DIGIT = /^[0-9]$/;
const START = /^[\p{L}_]$/u;
const PART = /^[\p{L}\p{Nd}_]$/u;

export function tokenize(source: string): Token[] {
  const tokens: Token[] = [];
  let i = 0;
  let line = 1;
  let column = 1;

  const step = (): void => {
    if (source.charAt(i) === NL) {
      line += 1;
      column = 1;
    } else {
      column += 1;
    }
    i += 1;
  };

  while (i < source.length) {
    const ch = source.charAt(i);
    if (ch === ' ' || ch === TAB || ch === CR || ch === NL) {
      step();
      continue;
    }
    if (ch === '#') {
      while (i < source.length && source.charAt(i) !== NL) {
        step();
      }
      continue;
    }
    const startLine = line;
    const startColumn = column;
    if (ch === DQ) {
      step();
      let text = '';
      let closed = false;
      while (i < source.length) {
        const c = source.charAt(i);
        if (c === DQ) {
          step();
          closed = true;
          break;
        }
        if (c === BS) {
          const esc = source.charAt(i + 1);
          if (esc === DQ) {
            text += DQ;
          } else if (esc === BS) {
            text += BS;
          } else if (esc === 'n') {
            text += NL;
          } else {
            throw new SyntaxFault('gecersiz kacis', line, column);
          }
          step();
          step();
          continue;
        }
        text += c;
        step();
      }
      if (!closed) {
        throw new SyntaxFault('kapanmamis metin', startLine, startColumn);
      }
      tokens.push({ kind: 'str', text, line: startLine, column: startColumn });
      continue;
    }
    if (DIGIT.test(ch)) {
      let text = '';
      while (i < source.length && DIGIT.test(source.charAt(i))) {
        text += source.charAt(i);
        step();
      }
      tokens.push({ kind: 'int', text, line: startLine, column: startColumn });
      continue;
    }
    if (START.test(ch)) {
      let text = '';
      while (i < source.length && PART.test(source.charAt(i))) {
        text += source.charAt(i);
        step();
      }
      const kind = KEYWORDS.has(text) ? 'kw' : 'ident';
      tokens.push({ kind, text, line: startLine, column: startColumn });
      continue;
    }
    let matched: string | null = null;
    for (const sym of SYMBOLS) {
      if (source.startsWith(sym, i)) {
        matched = sym;
        break;
      }
    }
    if (matched === null) {
      throw new SyntaxFault('tanimlanmayan karakter: ' + ch, startLine, startColumn);
    }
    for (let k = 0; k < matched.length; k += 1) {
      step();
    }
    tokens.push({ kind: 'op', text: matched, line: startLine, column: startColumn });
  }
  return tokens;
}
