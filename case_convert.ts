const VALID_NAME = /^[A-Za-z0-9_]*$/;

function assertValid(name: string): void {
  if (!VALID_NAME.test(name)) {
    throw new RangeError("name must contain only ASCII letters, digits and underscore");
  }
}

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

export function toCamel(name: string): string {
  assertValid(name);
  const parts = name.split("_").filter((p) => p.length > 0);
  let out = "";
  for (let i = 0; i < parts.length; i++) {
    const part = parts[i];
    if (i === 0) {
      out += part.toLowerCase();
    } else {
      out += part.charAt(0).toUpperCase() + part.slice(1);
    }
  }
  return out;
}
