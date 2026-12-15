const HEX_PATTERN = /^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/;

export function parseHex(text: string): { r: number; g: number; b: number } {
  if (typeof text !== "string" || !HEX_PATTERN.test(text)) {
    throw new RangeError("invalid hex color: " + String(text));
  }
  const body = text.slice(1);
  let digits: string;
  if (body.length === 3) {
    digits = body[0] + body[0] + body[1] + body[1] + body[2] + body[2];
  } else {
    digits = body;
  }
  const r = parseInt(digits.slice(0, 2), 16);
  const g = parseInt(digits.slice(2, 4), 16);
  const b = parseInt(digits.slice(4, 6), 16);
  return { r, g, b };
}

function checkComponent(name: string, value: number): void {
  if (typeof value !== "number" || !Number.isInteger(value) || value < 0 || value > 255) {
    throw new RangeError(name + " must be an integer between 0 and 255, got " + String(value));
  }
}

function toTwoDigits(value: number): string {
  const s = value.toString(16);
  return s.length === 1 ? "0" + s : s;
}

export function toHex(c: { r: number; g: number; b: number }): string {
  checkComponent("r", c.r);
  checkComponent("g", c.g);
  checkComponent("b", c.b);
  return "#" + toTwoDigits(c.r) + toTwoDigits(c.g) + toTwoDigits(c.b);
}
