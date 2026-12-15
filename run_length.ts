export function encode(text: string): string {
  if (text.length === 0) {
    return "";
  }
  const chars: string[] = Array.from(text);
  let out = "";
  let i = 0;
  while (i < chars.length) {
    const ch = chars[i];
    if (ch >= "0" && ch <= "9") {
      throw new RangeError("digits are not allowed in the input");
    }
    let count = 1;
    while (i + count < chars.length && chars[i + count] === ch) {
      count++;
    }
    out += String(count) + ch;
    i += count;
  }
  return out;
}

function isDigit(ch: string): boolean {
  return ch >= "0" && ch <= "9";
}

export function decode(code: string): string {
  if (code.length === 0) {
    return "";
  }
  const chars: string[] = Array.from(code);
  let out = "";
  let i = 0;
  while (i < chars.length) {
    let digits = "";
    while (i < chars.length && isDigit(chars[i])) {
      digits += chars[i];
      i++;
    }
    if (digits.length === 0) {
      throw new RangeError("missing count before character");
    }
    if (digits[0] === "0") {
      throw new RangeError("count must be a positive integer without leading zero");
    }
    if (i >= chars.length) {
      throw new RangeError("trailing count without character");
    }
    const count = Number(digits);
    if (!Number.isSafeInteger(count) || count < 1) {
      throw new RangeError("invalid count");
    }
    const ch = chars[i];
    out += ch.repeat(count);
    i++;
  }
  return out;
}
