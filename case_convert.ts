const VALID_INPUT = /^[A-Za-z0-9_]*$/;

function assertValid(name: string): void {
  if (!VALID_INPUT.test(name)) {
    throw new RangeError(
      `invalid character in input: only ASCII letters, digits and '_' are allowed: ${JSON.stringify(name)}`
    );
  }
}

/**
 * Converts a camelCase or PascalCase name to snake_case.
 * Every uppercase letter (except at the start) gets an '_' before it,
 * and the whole result is lowercased.
 */
export function toSnake(name: string): string {
  assertValid(name);
  let out = "";
  for (let i = 0; i < name.length; i++) {
    const ch = name.charAt(i);
    const isUpper = ch >= "A" && ch <= "Z";
    if (isUpper && i > 0) {
      out += "_";
    }
    out += isUpper ? ch.toLowerCase() : ch;
  }
  return out;
}

/**
 * Converts a snake_case name to camelCase.
 * The first non-empty part is lowercased at its first letter; each following
 * non-empty part gets an uppercased first character. Empty parts are dropped.
 */
export function toCamel(name: string): string {
  assertValid(name);
  const parts = name.split("_").filter((p) => p.length > 0);
  let out = "";
  for (let i = 0; i < parts.length; i++) {
    const part = parts[i] as string;
    const first = part.charAt(0);
    const rest = part.slice(1);
    if (i === 0) {
      out += first.toLowerCase() + rest;
    } else {
      out += first.toUpperCase() + rest;
    }
  }
  return out;
}
