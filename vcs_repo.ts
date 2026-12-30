import { hashText } from './vcs_hash';
import { ObjectStore, NotFoundError, type Files } from './vcs_store';
import { History, type Commit } from './vcs_history';
import { mergeFiles } from './vcs_merge';

export class RepoError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'RepoError';
  }
}

type Status = { added: string[]; modified: string[]; deleted: string[] };
type MergeState = { theirs: string; snapshot: Map<string, string> };

function toMap(files: Files): Map<string, string> {
  return new Map(Object.entries(files));
}

function toRecord(m: Map<string, string>): Files {
  const r: Files = {};
  for (const [k, v] of m) r[k] = v;
  return r;
}

function sameMap(a: Map<string, string>, b: Map<string, string>): boolean {
  if (a.size !== b.size) return false;
  for (const [k, v] of a) {
    if (b.get(k) !== v) return false;
  }
  return true;
}

function computeStatus(head: Map<string, string>, work: Map<string, string>): Status {
  const added: string[] = [];
  const modified: string[] = [];
  const deleted: string[] = [];
  for (const [p, c] of work) {
    const h = head.get(p);
    if (h === undefined) added.push(p);
    else if (h !== c) modified.push(p);
  }
  for (const p of head.keys()) {
    if (!work.has(p)) deleted.push(p);
  }
  return { added: added.sort(), modified: modified.sort(), deleted: deleted.sort() };
}

function checkPath(path: string): void {
  if (path === '' || path.startsWith('/')) throw new RepoError(`invalid path: ${path}`);
  for (const part of path.split('/')) {
    if (part === '' || part === '.' || part === '..') throw new RepoError(`invalid path: ${path}`);
  }
}

export class Repository {
  private readonly store = new ObjectStore();
  private readonly history = new History();
  private readonly branchMap = new Map<string, string | null>([['main', null]]);
  private currentName = 'main';
  private work = new Map<string, string>();
  private merging: MergeState | null = null;

  private headId(): string | null {
    return this.branchMap.get(this.currentName) ?? null;
  }

  private filesOf(id: string): Map<string, string> {
    const c = this.history.get(id);
    const m = new Map<string, string>();
    for (const [p, bid] of Object.entries(c.files)) m.set(p, this.store.getBlob(bid));
    return m;
  }

  private headFiles(): Map<string, string> {
    const h = this.headId();
    return h === null ? new Map<string, string>() : this.filesOf(h);
  }

  private dirty(): boolean {
    const s = computeStatus(this.headFiles(), this.work);
    return s.added.length + s.modified.length + s.deleted.length > 0;
  }

  private makeCommit(message: string, author: string, now: number, parents: string[]): string {
    const files: Record<string, string> = {};
    for (const [p, c] of this.work) files[p] = this.store.putBlob(c);
    const entries = Object.keys(files).sort().map((k) => [k, files[k]]);
    const base = hashText(JSON.stringify([parents, entries, message, author, now]));
    let id = base;
    for (let k = 1; this.history.has(id); k++) id = `${base}-${k}`;
    const commit: Commit = { id, parents, files, message, author, time: now };
    this.history.add(commit);
    this.branchMap.set(this.currentName, id);
    this.merging = null;
    return id;
  }

  write(path: string, content: string): void {
    checkPath(path);
    this.work.set(path, content);
  }

  remove(path: string): void {
    checkPath(path);
    if (!this.work.has(path)) throw new NotFoundError(`no file ${path}`);
    this.work.delete(path);
  }

  read(path: string): string {
    checkPath(path);
    const v = this.work.get(path);
    if (v === undefined) throw new NotFoundError(`no file ${path}`);
    return v;
  }

  list(): string[] {
    return [...this.work.keys()].sort();
  }

  status(): { added: string[]; modified: string[]; deleted: string[] } {
    return computeStatus(this.headFiles(), this.work);
  }

  commit(message: string, author: string, now: number): string {
    if (message.trim() === '') throw new RepoError('empty message');
    if (this.merging === null && !this.dirty()) throw new RepoError('nothing to commit');
    const parents: string[] = [];
    const head = this.headId();
    if (head !== null) parents.push(head);
    if (this.merging !== null) parents.push(this.merging.theirs);
    return this.makeCommit(message, author, now, parents);
  }

  branch(name: string): void {
    if (!/^[a-z0-9-]+$/.test(name)) throw new RepoError(`invalid branch name: ${name}`);
    const head = this.headId();
    if (head === null) throw new RepoError('no commit to branch from');
    if (this.branchMap.has(name)) throw new RepoError(`branch exists: ${name}`);
    this.branchMap.set(name, head);
  }

  branches(): string[] {
    return [...this.branchMap.keys()].sort();
  }

  current(): string {
    return this.currentName;
  }

  head(): string | null {
    return this.headId();
  }

  checkout(name: string): void {
    if (!this.branchMap.has(name)) throw new NotFoundError(`unknown branch ${name}`);
    if (this.merging !== null) throw new RepoError('merge in progress');
    if (this.dirty()) throw new RepoError('uncommitted changes');
    this.currentName = name;
    this.work = this.headFiles();
  }

  merge(name: string, author: string, now: number): { kind: 'up-to-date' | 'fast-forward' | 'merged' | 'conflict'; conflicts: string[] } {
    if (this.merging !== null) throw new RepoError('merge in progress');
    if (this.dirty()) throw new RepoError('uncommitted changes');
    const ours = this.headId();
    if (ours === null) throw new RepoError('no commit to merge into');
    const theirsOpt = this.branchMap.get(name);
    if (theirsOpt === undefined) throw new NotFoundError(`unknown branch ${name}`);
    if (theirsOpt === null || theirsOpt === ours || this.history.isAncestor(theirsOpt, ours)) {
      return { kind: 'up-to-date', conflicts: [] };
    }
    const theirs = theirsOpt;
    if (this.history.isAncestor(ours, theirs)) {
      this.branchMap.set(this.currentName, theirs);
      this.work = this.filesOf(theirs);
      return { kind: 'fast-forward', conflicts: [] };
    }
    const bases = this.history.mergeBases(ours, theirs);
    const baseFiles: Files = bases.length > 0 ? toRecord(this.filesOf(bases[0])) : {};
    const r = mergeFiles(baseFiles, toRecord(this.headFiles()), toRecord(this.filesOf(theirs)));
    this.merging = { theirs, snapshot: new Map(this.work) };
    this.work = toMap(r.files);
    if (r.conflicts.length === 0) {
      this.makeCommit(`Merge ${name}`, author, now, [ours, theirs]);
      return { kind: 'merged', conflicts: [] };
    }
    return { kind: 'conflict', conflicts: [...r.conflicts] };
  }

  abortMerge(): void {
    const m = this.merging;
    if (m === null) throw new RepoError('no merge in progress');
    this.work = new Map(m.snapshot);
    this.merging = null;
  }

  log(): Commit[] {
    const h = this.headId();
    if (h === null) return [];
    return this.history.ancestors(h).map((id) => this.history.get(id));
  }

  show(id: string, path: string): string {
    const c = this.history.get(id);
    const bid = new Map(Object.entries(c.files)).get(path);
    if (bid === undefined) throw new NotFoundError(`no file ${path} in ${id}`);
    return this.store.getBlob(bid);
  }

  revert(id: string, author: string, now: number): { kind: 'reverted' | 'conflict'; conflicts: string[] } {
    if (this.merging !== null) throw new RepoError('merge in progress');
    if (this.dirty()) throw new RepoError('uncommitted changes');
    const c = this.history.get(id);
    if (c.parents.length >= 2) throw new RepoError('cannot revert a merge commit');
    const head = this.headId();
    if (head === null) throw new RepoError('no commit to revert on');
    const parentFiles = c.parents.length === 0 ? new Map<string, string>() : this.filesOf(c.parents[0]);
    const cur = this.headFiles();
    const r = mergeFiles(toRecord(this.filesOf(id)), toRecord(cur), toRecord(parentFiles));
    if (r.conflicts.length > 0) return { kind: 'conflict', conflicts: [...r.conflicts] };
    const result = toMap(r.files);
    if (sameMap(result, cur)) throw new RepoError('revert produces the current commit');
    this.work = result;
    this.makeCommit(`Revert ${id}`, author, now, [head]);
    return { kind: 'reverted', conflicts: [] };
  }
}
