const VALID_NAME = /^[A-Za-z0-9_]*$/;

function assertValid(name: string): void {
  if (!VALID_NAME.test(name)) {
    throw new RangeError("invalid character in name: only ASCII letters, digits and '_' are allowed");
  }
}

export function toSnake(name: string): string {
  assertValid(name);
  let out = "";
  for (let i = 0; i < name.length; i++) {
    const ch = name[i];
    if (i > 0 && ch >= "A" && ch <= "Z") {
      out += "_";
    }
    out += ch.toLowerCase();
  }
  return out;
}

export function toCamel(name: string): string {
  assertValid(name);
  const parts = name.split("_").filter((p) => p.length > 0);
  if (parts.length === 0) {
    return "";
  }
  let out = parts[0].toLowerCase();
  for (let i = 1; i < parts.length; i++) {
    const part = parts[i];
    out += part.charAt(0).toUpperCase() + part.slice(1);
  }
  return out;
}
