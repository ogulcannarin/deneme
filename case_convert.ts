const VALID_NAME = /^[A-Za-z0-9_]*$/;

function assertValid(name: string): void {
  if (!VALID_NAME.test(name)) {
    throw new RangeError('name must contain only ASCII letters, digits and underscore');
  }
}

export function toSnake(name: string): string {
  assertValid(name);
  let out = '';
  for (let i = 0; i < name.length; i++) {
    const ch = name[i];
    if (ch >= 'A' && ch <= 'Z') {
      if (i > 0) {
        out += '_';
      }
      out += ch.toLowerCase();
    } else {
      out += ch;
    }
  }
  return out;
}

export function toCamel(name: string): string {
  assertValid(name);
  const parts = name.split('_').filter((p) => p.length > 0);
  return parts
    .map((p, i) => (i === 0 ? p.toLowerCase() : p[0].toUpperCase() + p.slice(1)))
    .join('');
}
