type Token =
  | { readonly kind: "lit"; readonly ch: string }
  | { readonly kind: "any" }
  | { readonly kind: "star" };

/**
 * Splits the pattern into tokens. A backslash makes the next character literal.
 * A pattern ending in a lone backslash is rejected with a RangeError.
 */
function tokenize(pattern: string): Token[] {
  const chars = Array.from(pattern);
  const tokens: Token[] = [];
  let i = 0;
  while (i < chars.length) {
    const c = chars[i];
    if (c === "\\") {
      if (i + 1 >= chars.length) {
        throw new RangeError("pattern ends with a lone backslash");
      }
      tokens.push({ kind: "lit", ch: chars[i + 1] });
      i += 2;
    } else if (c === "?") {
      tokens.push({ kind: "any" });
      i += 1;
    } else if (c === "*") {
      tokens.push({ kind: "star" });
      i += 1;
    } else {
      tokens.push({ kind: "lit", ch: c });
      i += 1;
    }
  }
  return tokens;
}

/**
 * Matches the whole text against a glob pattern: `?` matches exactly one
 * character, `*` matches zero or more characters, `\` escapes the next character.
 * Uses greedy two-pointer matching with backtracking to the last star,
 * which runs in polynomial time (no exponential blow-up).
 */
export function matches(pattern: string, text: string): boolean {
  const tokens = tokenize(pattern);
  const s = Array.from(text);

  let i = 0; // index into tokens
  let j = 0; // index into s
  let starIdx = -1; // token index of the last star seen
  let mark = 0; // text index matched by that star so far

  while (j < s.length) {
    const tok = i < tokens.length ? tokens[i] : undefined;
    if (tok !== undefined && tok.kind === "star") {
      starIdx = i;
      mark = j;
      i += 1;
    } else if (
      tok !== undefined &&
      (tok.kind === "any" || (tok.kind === "lit" && tok.ch === s[j]))
    ) {
      i += 1;
      j += 1;
    } else if (starIdx !== -1) {
      i = starIdx + 1;
      mark += 1;
      j = mark;
    } else {
      return false;
    }
  }

  while (i < tokens.length && tokens[i].kind === "star") {
    i += 1;
  }
  return i === tokens.length;
}
