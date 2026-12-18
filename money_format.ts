export class MoneyError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'MoneyError';
  }
}

export type Locale = 'en-US' | 'de-DE' | 'tr-TR';

interface LocaleConfig {
  thou: string;
  dec: string;
  suffix: boolean;
}

const LOCALES = new Map<string, LocaleConfig>([
  ['en-US', { thou: ',', dec: '.', suffix: false }],
  ['de-DE', { thou: '.', dec: ',', suffix: true }],
  ['tr-TR', { thou: '.', dec: ',', suffix: false }],
]);

const SYMBOLS = new Map<string, string>([
  ['USD', '$'],
  ['EUR', '€'],
  ['GBP', '£'],
  ['TRY', '₺'],
]);

const SYMBOL_CODES = new Map<string, string>([
  ['$', 'USD'],
  ['€', 'EUR'],
  ['£', 'GBP'],
  ['₺', 'TRY'],
]);

function getConfig(locale: string): LocaleConfig {
  const cfg = LOCALES.get(locale);
  if (cfg === undefined) {
    throw new MoneyError('unsupported locale: ' + String(locale));
  }
  return cfg;
}

function escapeRe(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

function groupDigits(s: string, sep: string): string {
  const parts: string[] = [];
  let rest = s;
  while (rest.length > 3) {
    parts.unshift(rest.slice(-3));
    rest = rest.slice(0, -3);
  }
  parts.unshift(rest);
  return parts.join(sep);
}

function numPattern(cfg: LocaleConfig): string {
  const int = '(?:\\d+|\\d{1,3}(?:' + escapeRe(cfg.thou) + '\\d{3})+)';
  return '(' + int + ')(?:' + escapeRe(cfg.dec) + '(\\d{2}))?';
}

export function formatMoney(minor: number, currency: string, locale: Locale): string {
  const cfg = getConfig(locale);
  if (!Number.isInteger(minor)) {
    throw new MoneyError('minor must be an integer');
  }
  if (typeof currency !== 'string' || !/^[A-Z]{3}$/.test(currency)) {
    throw new MoneyError('currency must be 3 upper-case letters');
  }
  const neg = minor < 0;
  const padded = String(Math.abs(minor)).padStart(3, '0');
  const whole = groupDigits(padded.slice(0, -2), cfg.thou);
  const num = whole + cfg.dec + padded.slice(-2);
  const sign = neg ? '-' : '';
  const sym = SYMBOLS.get(currency);
  if (cfg.suffix) {
    return sym !== undefined ? sign + num + ' ' + sym : sign + num + ' ' + currency;
  }
  return sym !== undefined ? sign + sym + num : sign + currency + ' ' + num;
}

export function parseMoney(text: string, locale: Locale): { minor: number; currency: string } {
  if (typeof text !== 'string') {
    throw new MoneyError('text must be a string');
  }
  const cfg = getConfig(locale);
  const t = text.trim();
  if (t === '') {
    throw new MoneyError('empty money text');
  }
  const num = numPattern(cfg);
  const symClass = '[$€£₺]';
  const codeClass = '[A-Z]{3}';
  let sign: string | undefined;
  let cur: string;
  let intS: string;
  let fracS: string | undefined;
  if (cfg.suffix) {
    const re = new RegExp('^(-)?' + num + ' (' + symClass + '|' + codeClass + ')$');
    const m = re.exec(t);
    if (m === null) {
      throw new MoneyError('cannot parse money: ' + text);
    }
    sign = m[1];
    intS = m[2];
    fracS = m[3];
    cur = m[4];
  } else {
    const symRe = new RegExp('^(-)?(' + symClass + ')' + num + '$');
    const codeRe = new RegExp('^(-)?(' + codeClass + ') ' + num + '$');
    const ms = symRe.exec(t);
    if (ms !== null) {
      sign = ms[1];
      cur = ms[2];
      intS = ms[3];
      fracS = ms[4];
    } else {
      const mc = codeRe.exec(t);
      if (mc === null) {
        throw new MoneyError('cannot parse money: ' + text);
      }
      sign = mc[1];
      cur = mc[2];
      intS = mc[3];
      fracS = mc[4];
    }
  }
  const code = SYMBOL_CODES.get(cur) ?? cur;
  const digits = intS.split(cfg.thou).join('');
  const units = Number(digits) * 100 + Number(fracS ?? '00');
  if (!Number.isSafeInteger(units)) {
    throw new MoneyError('amount out of range');
  }
  const minor = sign === '-' && units !== 0 ? -units : units;
  return { minor, currency: code };
}

export function allocate(minor: number, ratios: number[]): number[] {
  if (!Number.isInteger(minor) || minor < 0) {
    throw new MoneyError('minor must be a non-negative integer');
  }
  if (!Array.isArray(ratios)) {
    throw new MoneyError('ratios must be an array');
  }
  let sum = 0;
  for (const r of ratios) {
    if (typeof r !== 'number' || !Number.isFinite(r) || r < 0) {
      throw new MoneyError('ratios must be finite and non-negative');
    }
    sum += r;
  }
  if (!(sum > 0) || !Number.isFinite(sum)) {
    throw new MoneyError('ratio sum must be positive');
  }
  const shares: number[] = [];
  const rems: number[] = [];
  let used = 0;
  for (let i = 0; i < ratios.length; i++) {
    const exact = (minor * ratios[i]) / sum;
    const f = Math.floor(exact);
    shares.push(f);
    rems.push(exact - f);
    used += f;
  }
  const left = minor - used;
  const order = Array.from({ length: ratios.length }, (_, i) => i);
  order.sort((a, b) => rems[b] - rems[a] || a - b);
  for (let k = 0; k < left && k < order.length; k++) {
    shares[order[k]] += 1;
  }
  return shares;
}
