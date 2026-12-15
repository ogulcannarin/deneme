function isAsciiDigit(ch: string): boolean {
  return ch.length === 1 && ch >= "0" && ch <= "9";
}

export function encode(text: string): string {
  const chars: string[] = Array.from(text);
  let out = "";
  let i = 0;
  while (i < chars.length) {
    const ch = chars[i];
    if (isAsciiDigit(ch)) {
      throw new RangeError("digits are not allowed in input");
    }
    let j = i + 1;
    while (j < chars.length && chars[j] === ch) {
      if (isAsciiDigit(chars[j])) {
        throw new RangeError("digits are not allowed in input");
      }
      j++;
    }
    out += String(j - i) + ch;
    i = j;
  }
  return out;
}

export function decode(code: string): string {
  const chars: string[] = Array.from(code);
  const n = chars.length;
  let out = "";
  let i = 0;
  while (i < n) {
    const start = i;
    while (i < n && isAsciiDigit(chars[i])) {
      i++;
    }
    if (i === start) {
      throw new RangeError("missing count before character");
    }
    if (i >= n) {
      throw new RangeError("count without a following character");
    }
    const digits = chars.slice(start, i).join("");
    if (digits[0] === "0") {
      throw new RangeError("leading zero or zero count is not allowed");
    }
    const count = Number(digits);
    if (count === 0) {
      throw new RangeError("zero count is not allowed");
    }
    const ch = chars[i];
    out += ch.repeat(count);
    i++;
  }
  return out;
}
