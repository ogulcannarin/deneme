import { names as exprNames } from './flow_expr';
import type { RetryPolicy } from './flow_retry';

export interface Step {
  id: string;
  needs: string[];
  when: string | null;
  priority: number;
  timeoutMs: number | null;
  retry: RetryPolicy;
}

export interface Definition {
  id: string;
  steps: Step[];
}

export interface DefinitionProblem {
  step: string | null;
  code: string;
}

export class DefinitionError extends Error {
  readonly problems: DefinitionProblem[];

  constructor(problems: DefinitionProblem[]) {
    super('invalid definition: ' + problems.map((p) => p.code).join(', '));
    this.name = 'DefinitionError';
    this.problems = problems;
  }
}

const ID_RE = /^[a-z][a-z0-9_]{0,30}$/;
const FLOW_KEYS = ['id', 'steps'];
const STEP_KEYS = ['id', 'needs', 'when', 'priority', 'timeoutMs', 'retry'];
const RETRY_KEYS = ['maxAttempts', 'baseMs', 'factor', 'maxMs'];

interface StepInfo {
  obj: Record<string, unknown> | null;
  label: string | null;
  badId: boolean;
  dup: boolean;
  badValue: boolean;
  needs: string[];
  unknownNeed: boolean;
  when: string | null;
  priority: number;
  timeoutMs: number | null;
  retry: RetryPolicy;
}

function isObj(v: unknown): v is Record<string, unknown> {
  return typeof v === 'object' && v !== null && !Array.isArray(v);
}

function isInt(v: unknown): v is number {
  return typeof v === 'number' && Number.isInteger(v);
}

function unknownKeys(o: Record<string, unknown>, allowed: string[]): boolean {
  return Object.keys(o).some((k) => !allowed.includes(k));
}

function defaultRetry(): RetryPolicy {
  return { maxAttempts: 1, baseMs: 0, factor: 1, maxMs: 0 };
}

function newInfo(): StepInfo {
  return {
    obj: null,
    label: null,
    badId: false,
    dup: false,
    badValue: false,
    needs: [],
    unknownNeed: false,
    when: null,
    priority: 0,
    timeoutMs: null,
    retry: defaultRetry(),
  };
}

function readRetry(raw: unknown): RetryPolicy | null {
  if (raw === undefined) return defaultRetry();
  if (!isObj(raw) || unknownKeys(raw, RETRY_KEYS)) return null;
  const ma = raw.maxAttempts === undefined ? 1 : raw.maxAttempts;
  const base = raw.baseMs === undefined ? 0 : raw.baseMs;
  const factor = raw.factor === undefined ? 1 : raw.factor;
  const maxMs = raw.maxMs === undefined ? 0 : raw.maxMs;
  if (!isInt(ma) || ma < 1 || ma > 10) return null;
  if (!isInt(base) || base < 0) return null;
  if (typeof factor !== 'number' || !Number.isFinite(factor) || factor < 1) return null;
  if (!isInt(maxMs) || maxMs < 0) return null;
  return { maxAttempts: ma, baseMs: base, factor: factor, maxMs: maxMs };
}

function allowedName(name: string, deps: Set<string>): boolean {
  const parts = name.split('.');
  if (parts[0] === 'input') return true;
  if (parts[0] !== 'steps' || parts.length < 3 || !deps.has(parts[1])) return false;
  if (parts[2] === 'state') return parts.length === 3;
  return parts[2] === 'output';
}

function closure(id: string | null, graph: Map<string, string[]>): Set<string> {
  const seen = new Set<string>();
  if (id === null) return seen;
  const stack: string[] = [...(graph.get(id) ?? [])];
  while (stack.length > 0) {
    const x = stack.pop() as string;
    if (seen.has(x)) continue;
    seen.add(x);
    for (const y of graph.get(x) ?? []) stack.push(y);
  }
  return seen;
}

function hasCycle(graph: Map<string, string[]>): boolean {
  const mark = new Map<string, number>();
  const visit = (id: string): boolean => {
    const m = mark.get(id);
    if (m === 1) return true;
    if (m === 2) return false;
    mark.set(id, 1);
    for (const d of graph.get(id) ?? []) {
      if (visit(d)) return true;
    }
    mark.set(id, 2);
    return false;
  };
  for (const id of graph.keys()) {
    if (visit(id)) return true;
  }
  return false;
}

export function parseDefinition(input: unknown): Definition {
  if (!isObj(input)) throw new DefinitionError([{ step: null, code: 'bad_value' }]);
  const problems: DefinitionProblem[] = [];
  const flowId = input.id;
  if (typeof flowId !== 'string' || !ID_RE.test(flowId)) {
    problems.push({ step: null, code: 'bad_id' });
  }
  const rawSteps = input.steps;
  const stepsOk = Array.isArray(rawSteps) && rawSteps.length >= 1 && rawSteps.length <= 100;
  if (!stepsOk || unknownKeys(input, FLOW_KEYS)) {
    problems.push({ step: null, code: 'bad_value' });
  }
  if (!stepsOk) throw new DefinitionError(problems);
  const items = rawSteps as unknown[];

  const infos: StepInfo[] = [];
  const allIds = new Set<string>();
  for (const it of items) {
    const info = newInfo();
    infos.push(info);
    if (!isObj(it)) {
      info.badValue = true;
      continue;
    }
    info.obj = it;
    const rawId = it.id;
    if (typeof rawId !== 'string') {
      info.badId = true;
    } else {
      info.label = rawId;
      if (!ID_RE.test(rawId)) info.badId = true;
      if (allIds.has(rawId)) info.dup = true;
      else allIds.add(rawId);
    }
    if (unknownKeys(it, STEP_KEYS)) info.badValue = true;
    const rawNeeds = it.needs;
    if (rawNeeds === undefined) {
      // no needs
    } else if (Array.isArray(rawNeeds)) {
      for (const e of rawNeeds) {
        if (typeof e === 'string') info.needs.push(e);
        else info.badValue = true;
      }
    } else {
      info.badValue = true;
    }
    const rawWhen = it.when;
    if (typeof rawWhen === 'string') info.when = rawWhen;
    else if (rawWhen !== undefined && rawWhen !== null) info.badValue = true;
    const rawPriority = it.priority;
    if (rawPriority !== undefined) {
      if (isInt(rawPriority)) info.priority = rawPriority;
      else info.badValue = true;
    }
    const rawTimeout = it.timeoutMs;
    if (rawTimeout !== undefined && rawTimeout !== null) {
      if (isInt(rawTimeout) && rawTimeout > 0) info.timeoutMs = rawTimeout;
      else info.badValue = true;
    }
    const retry = readRetry(it.retry);
    if (retry === null) info.badValue = true;
    else info.retry = retry;
  }

  for (const info of infos) {
    if (info.obj === null) continue;
    info.unknownNeed = info.needs.some((n) => n === info.label || !allIds.has(n));
  }

  const structural =
    problems.some((p) => p.code === 'bad_id') ||
    infos.some((i) => i.badId || i.dup || i.unknownNeed);

  const graph = new Map<string, string[]>();
  for (const info of infos) {
    if (info.obj !== null && info.label !== null) {
      const own = info.label;
      graph.set(
        own,
        info.needs.filter((n) => allIds.has(n) && n !== own),
      );
    }
  }

  for (const info of infos) {
    const codes: string[] = [];
    if (info.badId) codes.push('bad_id');
    if (info.dup) codes.push('duplicate_id');
    if (info.unknownNeed) codes.push('unknown_need');
    const w = info.when;
    if (info.obj !== null && w !== null) {
      let found: string[] | null = null;
      try {
        found = exprNames(w);
      } catch {
        codes.push('bad_when');
      }
      if (found !== null && !structural) {
        const deps = closure(info.label, graph);
        if (!found.every((nm) => allowedName(nm, deps))) codes.push('bad_when');
      }
    }
    if (info.badValue) codes.push('bad_value');
    for (const code of codes) problems.push({ step: info.label, code: code });
  }

  if (!structural && hasCycle(graph)) problems.push({ step: null, code: 'cycle' });
  if (problems.length > 0) throw new DefinitionError(problems);

  const steps: Step[] = infos.map((info) => ({
    id: info.label ?? '',
    needs: info.needs.slice(),
    when: info.when,
    priority: info.priority,
    timeoutMs: info.timeoutMs,
    retry: { ...info.retry },
  }));
  return { id: flowId as string, steps: steps };
}

export function order(def: Definition): string[] {
  const done = new Set<string>();
  const out: string[] = [];
  const remaining = def.steps.slice();
  while (remaining.length > 0) {
    let best = -1;
    for (let i = 0; i < remaining.length; i++) {
      const s = remaining[i];
      if (!s.needs.every((n) => done.has(n))) continue;
      if (best < 0 || s.priority > remaining[best].priority) best = i;
    }
    if (best < 0) break;
    const picked = remaining.splice(best, 1)[0];
    done.add(picked.id);
    out.push(picked.id);
  }
  return out;
}
