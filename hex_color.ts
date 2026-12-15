export interface RgbColor {
  r: number;
  g: number;
  b: number;
}

const HEX_PATTERN = /^#(?:([0-9a-fA-F]{3})|([0-9a-fA-F]{6}))$/;

function checkComponent(name: string, value: unknown): number {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 0 || value > 255) {
    throw new RangeError(`${name} must be an integer from 0 to 255`);
  }
  return value;
}

export function parseHex(text: string): { r: number; g: number; b: number } {
  if (typeof text !== "string") {
    throw new RangeError("hex color must be a string");
  }
  const match = HEX_PATTERN.exec(text);
  if (match === null) {
    throw new RangeError(`invalid hex color: ${JSON.stringify(text)}`);
  }
  let digits: string;
  if (match[1] !== undefined) {
    const short = match[1];
    digits = short[0] + short[0] + short[1] + short[1] + short[2] + short[2];
  } else {
    digits = match[2] as string;
  }
  const r = parseInt(digits.slice(0, 2), 16);
  const g = parseInt(digits.slice(2, 4), 16);
  const b = parseInt(digits.slice(4, 6), 16);
  return { r, g, b };
}

export function toHex(c: { r: number; g: number; b: number }): string {
  const r = checkComponent("r", c.r);
  const g = checkComponent("g", c.g);
  const b = checkComponent("b", c.b);
  const part = (n: number): string => n.toString(16).padStart(2, "0");
  return `#${part(r)}${part(g)}${part(b)}`;
}
