import { PatternError } from './rx_syntax';
import type { Match } from './rx_match';

function isDigitChar(s: string): boolean {
  return s.length === 1 && s >= '0' && s <= '9';
}

function groupText(match: Match, k: number): string {
  return match.groups[k - 1] ?? '';
}

function hasKey(obj: Record<string, string | null>, key: string): boolean {
  return Object.keys(obj).indexOf(key) >= 0;
}

export function expand(template: string, match: Match): string {
  const groupCount = match.groups.length;
  let out = '';
  let i = 0;
  while (i < template.length) {
    const ch = template.charAt(i);
    if (ch !== '$') {
      out += ch;
      i++;
      continue;
    }
    const nx = template.charAt(i + 1);
    if (nx === '') {
      out += '$';
      i++;
      continue;
    }
    if (nx === '$') {
      out += '$';
      i += 2;
      continue;
    }
    if (nx === '&') {
      out += match.text;
      i += 2;
      continue;
    }
    if (nx === '<') {
      const close = template.indexOf('>', i + 2);
      if (close < 0) {
        out += '$';
        i++;
        continue;
      }
      const name = template.slice(i + 2, close);
      if (!hasKey(match.named, name)) throw new PatternError('unknown group name', i);
      out += match.named[name] ?? '';
      i = close + 1;
      continue;
    }
    if (isDigitChar(nx)) {
      const d2 = template.charAt(i + 2);
      if (isDigitChar(d2)) {
        const two = Number(nx + d2);
        if (two >= 1 && two <= groupCount) {
          out += groupText(match, two);
          i += 3;
          continue;
        }
      }
      const one = Number(nx);
      if (one >= 1) {
        if (one > groupCount) throw new PatternError('unknown group number', i);
        out += groupText(match, one);
        i += 2;
        continue;
      }
      // $0 is not a group reference: keep the literal '$'
      out += '$';
      i++;
      continue;
    }
    out += '$';
    i++;
  }
  return out;
}
