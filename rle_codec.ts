/**
 * Run-length encoding over Unicode code points.
 *
 * encode: "aaabcc" -> "3a1b2c". Input containing any Unicode decimal digit
 * (\p{Nd}) is rejected with RangeError so the encoded form stays unambiguous.
 *
 * encodeCompact: like encode, but a run of length 1 is written without its count
 * ("aaabcc" -> "3ab2c"). Input containing any Unicode decimal digit is rejected
 * with RangeError.
 *
 * decode: inverse of encode and encodeCompact. A character with no preceding
 * count is taken once. Malformed input (a trailing count, a count of 0, or a
 * count with leading zeros) throws RangeError.
 */

const DECIMAL_DIGIT = /^\p{Nd}$/u;
const ASCII_DIGIT = /^[0-9]$/;

export function encode(text: string): string {
  const chars = Array.from(text);
  let out = "";
  let i = 0;
  while (i < chars.length) {
    const ch = chars[i];
    if (DECIMAL_DIGIT.test(ch)) {
      throw new RangeError("encode: input must not contain digits");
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

export function encodeCompact(text: string): string {
  const chars = Array.from(text);
  let out = "";
  let i = 0;
  while (i < chars.length) {
    const ch = chars[i];
    if (DECIMAL_DIGIT.test(ch)) {
      throw new RangeError("encodeCompact: input must not contain digits");
    }
    let count = 1;
    while (i + count < chars.length && chars[i + count] === ch) {
      count++;
    }
    out += (count === 1 ? "" : String(count)) + ch;
    i += count;
  }
  return out;
}

export function decode(code: string): string {
  const chars = Array.from(code);
  let out = "";
  let digits = "";
  for (const ch of chars) {
    if (ASCII_DIGIT.test(ch)) {
      digits += ch;
      continue;
    }
    let count = 1;
    if (digits.length !== 0) {
      if (digits[0] === "0") {
        throw new RangeError("decode: count must not have leading zeros or be zero");
      }
      count = Number(digits);
      if (!Number.isSafeInteger(count)) {
        throw new RangeError("decode: count out of range");
      }
    }
    out += ch.repeat(count);
    digits = "";
  }
  if (digits.length !== 0) {
    throw new RangeError("decode: trailing count without a character");
  }
  return out;
}
