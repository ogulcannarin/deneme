import { diffLines, splitLines } from './vcs_diff';
import type { Files } from './vcs_store';

type Hunk = { s: number; e: number; lines: string[]; side: number };
type Cluster = { s: number; e: number; hunks: Hunk[] };

function nl(s: string): string {
  return s.length > 0 && !s.endsWith('\n') ? s + '\n' : s;
}

function hunksOf(base: string, side: string, sideNo: number): Hunk[] {
  const ops = diffLines(base, side);
  const res: Hunk[] = [];
  let bi = 0;
  let cur: Hunk | null = null;
  for (const op of ops) {
    if (op.kind === 'same') {
      cur = null;
      bi++;
      continue;
    }
    if (cur === null) {
      cur = { s: bi, e: bi, lines: [], side: sideNo };
      res.push(cur);
    }
    if (op.kind === 'del') {
      bi++;
      cur.e = bi;
    } else {
      cur.lines.push(op.line);
    }
  }
  return res;
}

export function mergeText(base: string, ours: string, theirs: string): { text: string; conflicts: number } {
  const baseLines = splitLines(base);
  const all: Hunk[] = [...hunksOf(base, ours, 0), ...hunksOf(base, theirs, 1)];
  all.sort((x, y) => x.s - y.s || x.e - y.e || x.side - y.side);
  const clusters: Cluster[] = [];
  let cur: Cluster | null = null;
  for (const h of all) {
    if (cur !== null && h.s <= cur.e) {
      cur.e = Math.max(cur.e, h.e);
      cur.hunks.push(h);
    } else {
      cur = { s: h.s, e: h.e, hunks: [h] };
      clusters.push(cur);
    }
  }
  const render = (cs: number, ce: number, hs: Hunk[]): string => {
    let s = '';
    let pos = cs;
    for (const h of hs) {
      for (let k = pos; k < h.s; k++) s += baseLines[k];
      for (const l of h.lines) s += l;
      pos = h.e;
    }
    for (let k = pos; k < ce; k++) s += baseLines[k];
    return s;
  };
  let text = '';
  let pos = 0;
  let conflicts = 0;
  for (const c of clusters) {
    for (let k = pos; k < c.s; k++) text += baseLines[k];
    const oh = c.hunks.filter((h) => h.side === 0);
    const th = c.hunks.filter((h) => h.side === 1);
    if (oh.length === 0) {
      text += render(c.s, c.e, th);
    } else if (th.length === 0) {
      text += render(c.s, c.e, oh);
    } else {
      const o = render(c.s, c.e, oh);
      const t = render(c.s, c.e, th);
      if (o === t) {
        text += o;
      } else {
        conflicts++;
        text = nl(text) + '<<<<<<< ours\n' + o;
        text = nl(text) + '=======\n' + t;
        text = nl(text) + '>>>>>>> theirs\n';
      }
    }
    pos = c.e;
  }
  for (let k = pos; k < baseLines.length; k++) text += baseLines[k];
  return { text, conflicts };
}

export function mergeFiles(base: Files, ours: Files, theirs: Files): { files: Files; conflicts: string[] } {
  const b = new Map(Object.entries(base));
  const o = new Map(Object.entries(ours));
  const t = new Map(Object.entries(theirs));
  const keys = new Set<string>([...b.keys(), ...o.keys(), ...t.keys()]);
  const files: Files = {};
  const conflicts: string[] = [];
  for (const p of keys) {
    const bv = b.get(p);
    const ov = o.get(p);
    const tv = t.get(p);
    let result: string | undefined;
    let conflict = false;
    if (ov === tv) {
      result = ov;
    } else if (ov === bv) {
      result = tv;
    } else if (tv === bv) {
      result = ov;
    } else if (ov === undefined || tv === undefined) {
      result = ov !== undefined ? ov : tv;
      conflict = true;
    } else {
      const r = mergeText(bv ?? '', ov, tv);
      result = r.text;
      conflict = r.conflicts > 0 || bv === undefined;
    }
    if (result !== undefined) files[p] = result;
    if (conflict) conflicts.push(p);
  }
  conflicts.sort();
  return { files, conflicts };
}
