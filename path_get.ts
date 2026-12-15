type Step =
  | { kind: "key"; key: string }
  | { kind: "index"; index: number };

function isKeyChar(c: string): boolean {
  return /^[A-Za-z0-9_$]$/.test(c);
}

function isDigit(c: string): boolean {
  return c >= "0" && c <= "9";
}

function parsePath(path: string): Step[] {
  if (path.length === 0) {
    throw new RangeError("empty path");
  }
  const steps: Step[] = [];
  const n = path.length;
  let i = 0;
  let expectKey = false;
  while (i < n) {
    const c = path[i];
    if (c === "[") {
      if (expectKey) {
        throw new RangeError("index after dot");
      }
      let j = i + 1;
      const start = j;
      while (j < n && isDigit(path[j])) {
        j++;
      }
      const digits = path.slice(start, j);
      if (digits.length === 0 || j >= n || path[j] !== "]") {
        throw new RangeError("invalid index");
      }
      if (digits.length > 1 && digits[0] === "0") {
        throw new RangeError("leading zero in index");
      }
      steps.push({ kind: "index", index: Number(digits) });
      expectKey = false;
      i = j + 1;
    } else if (isKeyChar(c)) {
      if (!(i === 0 || expectKey)) {
        throw new RangeError("unexpected key");
      }
      let j = i;
      while (j < n && isKeyChar(path[j])) {
        j++;
      }
      steps.push({ kind: "key", key: path.slice(i, j) });
      expectKey = false;
      i = j;
    } else if (c === ".") {
      if (i === 0 || expectKey) {
        throw new RangeError("invalid dot");
      }
      expectKey = true;
      i++;
    } else {
      throw new RangeError("invalid character in path");
    }
  }
  if (expectKey) {
    throw new RangeError("path ends with dot");
  }
  return steps;
}

export function getPath(obj: unknown, path: string): unknown {
  const steps = parsePath(path);
  let current: unknown = obj;
  for (const step of steps) {
    if (step.kind === "key") {
      if (typeof current !== "object" || current === null) {
        return undefined;
      }
      if (!Object.hasOwn(current, step.key)) {
        return undefined;
      }
      current = (current as Record<string, unknown>)[step.key];
    } else {
      if (!Array.isArray(current)) {
        return undefined;
      }
      if (step.index >= current.length) {
        return undefined;
      }
      current = current[step.index];
    }
  }
  return current;
}
