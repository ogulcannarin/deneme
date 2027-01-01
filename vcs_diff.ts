export type Op = { kind: 'same' | 'add' | 'del'; line: string };

export class PatchError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'PatchError';
  }
}

export function splitLines(text: string): string[] {
  const out: string[] = [];
  let start = 0;
  for (let i = 0; i < text.length; i++) {
    if (text[i] === '\n') {
      out.push(text.slice(start, i + 1));
      start = i + 1;
    }
  }
  if (start < text.length) out.push(text.slice(start));
  return out;
}

export function diffLines(before: string, after: string): Op[] {
  const a = splitLines(before);
  const b = splitLines(after);
  const ops: Op[] = [];
  let p = 0;
  while (p < a.length && p < b.length && a[p] === b[p]) {
    ops.push({ kind: 'same', line: a[p] });
    p++;
  }
  let ea = a.length;
  let eb = b.length;
  while (ea > p && eb > p && a[ea - 1] === b[eb - 1]) {
    ea--;
    eb--;
  }
  const n = ea - p;
  const m = eb - p;
  const W = m + 1;
  const dp = new Int32Array((n + 1) * W);
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      dp[i * W + j] =
        a[p + i] === b[p + j]
          ? dp[(i + 1) * W + j + 1] + 1
          : Math.max(dp[(i + 1) * W + j], dp[i * W + j + 1]);
    }
  }
  let i = 0;
  let j = 0;
  let dels: string[] = [];
  let adds: string[] = [];
  const flush = (): void => {
    for (const d of dels) ops.push({ kind: 'del', line: d });
    for (const ad of adds) ops.push({ kind: 'add', line: ad });
    dels = [];
    adds = [];
  };
  while (i < n || j < m) {
    if (i < n && j < m && a[p + i] === b[p + j]) {
      flush();
      ops.push({ kind: 'same', line: a[p + i] });
      i++;
      j++;
    } else if (j >= m || (i < n && dp[(i + 1) * W + j] >= dp[i * W + j + 1])) {
      dels.push(a[p + i]);
      i++;
    } else {
      adds.push(b[p + j]);
      j++;
    }
  }
  flush();
  for (let k = ea; k < a.length; k++) {
    ops.push({ kind: 'same', line: a[k] });
  }
  return ops;
}

export function applyOps(before: string, ops: Op[]): string {
  const src = splitLines(before);
  let pos = 0;
  let out = '';
  for (const op of ops) {
    if (op.kind === 'add') {
      out += op.line;
      continue;
    }
    if (pos >= src.length || src[pos] !== op.line) {
      throw new PatchError(`patch does not match text at line ${pos + 1}`);
    }
    if (op.kind === 'same') out += op.line;
    pos++;
  }
  if (pos !== src.length) throw new PatchError('text has leftover content');
  return out;
}
