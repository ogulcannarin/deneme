export class ColorError extends Error {}

export interface Color { r: number; g: number; b: number; a: number }

function fail(message: string): never {
  throw new ColorError(message);
}

const NAMED: Map<string, Color> = new Map<string, Color>([
  ['black', { r: 0, g: 0, b: 0, a: 1 }],
  ['white', { r: 255, g: 255, b: 255, a: 1 }],
  ['red', { r: 255, g: 0, b: 0, a: 1 }],
  ['green', { r: 0, g: 128, b: 0, a: 1 }],
  ['blue', { r: 0, g: 0, b: 255, a: 1 }],
  ['transparent', { r: 0, g: 0, b: 0, a: 0 }],
]);

function parseHex(hex: string): Color {
  if (!/^[0-9a-f]+$/.test(hex) || ![3, 4, 6, 8].includes(hex.length)) {
    fail(`invalid hex colour: #${hex}`);
  }
  let digits = hex;
  if (hex.length === 3 || hex.length === 4) {
    digits = hex.split('').map((ch) => ch + ch).join('');
  }
  const r = parseInt(digits.slice(0, 2), 16);
  const g = parseInt(digits.slice(2, 4), 16);
  const b = parseInt(digits.slice(4, 6), 16);
  const a = digits.length === 8 ? parseInt(digits.slice(6, 8), 16) / 255 : 1;
  return { r, g, b, a };
}

function parseChannel(piece: string): number {
  if (!/^\d+$/.test(piece)) fail(`invalid channel: ${piece}`);
  const value = Number(piece);
  if (value > 255) fail(`channel out of range: ${piece}`);
  return value;
}

function parseAlpha(piece: string): number {
  if (!/^(\d+\.?\d*|\.\d+)$/.test(piece)) fail(`invalid alpha: ${piece}`);
  const value = Number(piece);
  if (value < 0 || value > 1) fail(`alpha out of range: ${piece}`);
  return value;
}

function parsePercent(piece: string): number {
  const m = /^(\d+)%$/.exec(piece);
  if (!m) fail(`invalid percentage: ${piece}`);
  const value = Number(m[1]);
  if (value > 100) fail(`percentage out of range: ${piece}`);
  return value / 100;
}

function hslToColor(h: number, s: number, l: number, a: number): Color {
  const hue = ((h % 360) + 360) % 360;
  const c = (1 - Math.abs(2 * l - 1)) * s;
  const x = c * (1 - Math.abs(((hue / 60) % 2) - 1));
  const m = l - c / 2;
  let r1 = 0;
  let g1 = 0;
  let b1 = 0;
  if (hue < 60) {
    r1 = c; g1 = x;
  } else if (hue < 120) {
    r1 = x; g1 = c;
  } else if (hue < 180) {
    g1 = c; b1 = x;
  } else if (hue < 240) {
    g1 = x; b1 = c;
  } else if (hue < 300) {
    r1 = x; b1 = c;
  } else {
    r1 = c; b1 = x;
  }
  return {
    r: Math.round((r1 + m) * 255),
    g: Math.round((g1 + m) * 255),
    b: Math.round((b1 + m) * 255),
    a,
  };
}

function parseHue(piece: string): number {
  if (!/^-?\d+$/.test(piece)) fail(`invalid hue: ${piece}`);
  return Number(piece);
}

export function parseColor(text: string): Color {
  const s = text.trim().toLowerCase();
  if (s === '') fail('empty colour');
  if (s.charAt(0) === '#') return parseHex(s.slice(1));
  const named = NAMED.get(s);
  if (named !== undefined) {
    return { r: named.r, g: named.g, b: named.b, a: named.a };
  }
  const m = /^(rgba?|hsla?)\((.*)\)$/.exec(s);
  if (!m) fail(`unknown colour: ${text}`);
  const fn = m[1];
  const args = m[2].split(',').map((x) => x.trim());
  const withAlpha = fn === 'rgba' || fn === 'hsla';
  const expected = withAlpha ? 4 : 3;
  if (args.length !== expected) {
    fail(`${fn} takes ${expected} values, got ${args.length}`);
  }
  const a = withAlpha ? parseAlpha(args[3]) : 1;
  if (fn === 'rgb' || fn === 'rgba') {
    return { r: parseChannel(args[0]), g: parseChannel(args[1]), b: parseChannel(args[2]), a };
  }
  const h = parseHue(args[0]);
  const sat = parsePercent(args[1]);
  const light = parsePercent(args[2]);
  return hslToColor(h, sat, light, a);
}

function hex2(value: number): string {
  const n = Math.round(value);
  return (n < 16 ? '0' : '') + n.toString(16);
}

export function toHex(c: Color): string {
  const base = '#' + hex2(c.r) + hex2(c.g) + hex2(c.b);
  return c.a < 1 ? base + hex2(c.a * 255) : base;
}

export function toHsl(c: Color): { h: number; s: number; l: number } {
  const r = c.r / 255;
  const g = c.g / 255;
  const b = c.b / 255;
  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const d = max - min;
  const l = (max + min) / 2;
  let h = 0;
  let s = 0;
  if (d !== 0) {
    s = d / (1 - Math.abs(2 * l - 1));
    if (max === r) {
      h = ((((g - b) / d) % 6) + 6) % 6;
    } else if (max === g) {
      h = (b - r) / d + 2;
    } else {
      h = (r - g) / d + 4;
    }
    h = h * 60;
  }
  let hh = Math.round(h) % 360;
  if (hh < 0) hh += 360;
  return {
    h: hh,
    s: Math.round(s * 100),
    l: Math.round(l * 100),
  };
}

export function mix(a: Color, b: Color, share: number): Color {
  if (!(share >= 0 && share <= 1)) {
    throw new RangeError(`share must be between 0 and 1: ${share}`);
  }
  return {
    r: Math.round(a.r + (b.r - a.r) * share),
    g: Math.round(a.g + (b.g - a.g) * share),
    b: Math.round(a.b + (b.b - a.b) * share),
    a: a.a + (b.a - a.a) * share,
  };
}

function luminance(c: Color): number {
  const lin = (value: number): number => {
    const v = value / 255;
    return v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4);
  };
  return 0.2126 * lin(c.r) + 0.7152 * lin(c.g) + 0.0722 * lin(c.b);
}

export function contrast(a: Color, b: Color): number {
  const la = luminance(a);
  const lb = luminance(b);
  const hi = Math.max(la, lb);
  const lo = Math.min(la, lb);
  return (hi + 0.05) / (lo + 0.05);
}
