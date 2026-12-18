import type { HistoryEvent } from './flow_history';
import type { Definition } from './flow_definition';

export interface RunSummary {
  state: string;
  startedAt: number;
  endedAt: number | null;
  durationMs: number | null;
  retries: number;
  skipped: string[];
}

export interface StepStat {
  stepId: string;
  done: number;
  failures: number;
  avgMs: number | null;
  p95Ms: number | null;
}

interface Chain {
  total: number;
  seq: number[];
}

function bySeq(events: HistoryEvent[]): HistoryEvent[] {
  return events.slice().sort((a, b) => a.seq - b.seq);
}

export function summary(events: HistoryEvent[], runId: string): RunSummary {
  const mine = bySeq(events.filter((e) => e.runId === runId));
  const start = mine.find((e) => e.type === 'run_started');
  if (start === undefined) throw new RangeError('unknown run: ' + runId);
  let state = 'running';
  let endedAt: number | null = null;
  let retries = 0;
  const skipped: string[] = [];
  for (const e of mine) {
    if (e.type === 'step_retry') retries++;
    if (e.type === 'step_skipped' && e.stepId !== null && !skipped.includes(e.stepId)) {
      skipped.push(e.stepId);
    }
    if (e.type === 'run_done') {
      state = 'done';
      endedAt = e.at;
    } else if (e.type === 'run_failed') {
      state = 'failed';
      endedAt = e.at;
    } else if (e.type === 'run_cancelled') {
      state = 'cancelled';
      endedAt = e.at;
    }
  }
  skipped.sort();
  const durationMs = endedAt === null ? null : endedAt - start.at;
  return {
    state: state,
    startedAt: start.at,
    endedAt: endedAt,
    durationMs: durationMs,
    retries: retries,
    skipped: skipped,
  };
}

export function stepStats(events: HistoryEvent[]): StepStat[] {
  const sorted = bySeq(events);
  const starts = new Map<string, number>();
  const stats = new Map<string, { done: number; failures: number; durations: number[] }>();
  for (const e of sorted) {
    if (e.stepId === null) continue;
    const key = e.runId + '|' + e.stepId + '|' + String(e.attempt);
    if (e.type === 'step_started') {
      starts.set(key, e.at);
      if (!stats.has(e.stepId)) stats.set(e.stepId, { done: 0, failures: 0, durations: [] });
      continue;
    }
    const st = stats.get(e.stepId);
    if (st === undefined) continue;
    if (e.type === 'step_done') {
      st.done++;
      const s = starts.get(key);
      if (s !== undefined) st.durations.push(e.at - s);
    } else if (e.type === 'step_retry' || e.type === 'step_failed') {
      st.failures++;
    }
  }
  const out: StepStat[] = [];
  for (const [stepId, st] of stats) {
    let avgMs: number | null = null;
    let p95Ms: number | null = null;
    if (st.durations.length > 0) {
      const sum = st.durations.reduce((a, b) => a + b, 0);
      avgMs = Math.round(sum / st.durations.length);
      const ordered = st.durations.slice().sort((a, b) => a - b);
      const k = Math.ceil((95 * ordered.length) / 100);
      p95Ms = ordered[k - 1];
    }
    out.push({ stepId: stepId, done: st.done, failures: st.failures, avgMs: avgMs, p95Ms: p95Ms });
  }
  out.sort((a, b) => (a.stepId < b.stepId ? -1 : a.stepId > b.stepId ? 1 : 0));
  return out;
}

function better(a: Chain, b: Chain): boolean {
  if (a.total !== b.total) return a.total > b.total;
  const n = Math.min(a.seq.length, b.seq.length);
  for (let i = 0; i < n; i++) {
    if (a.seq[i] !== b.seq[i]) return a.seq[i] < b.seq[i];
  }
  return a.seq.length < b.seq.length;
}

export function criticalPath(def: Definition, events: HistoryEvent[], runId: string): string[] {
  const mine = bySeq(events.filter((e) => e.runId === runId));
  const starts = new Map<string, number>();
  const durations = new Map<string, number>();
  for (const e of mine) {
    if (e.stepId === null) continue;
    const key = e.stepId + '|' + String(e.attempt);
    if (e.type === 'step_started') {
      starts.set(key, e.at);
    } else if (e.type === 'step_done') {
      const s = starts.get(key);
      durations.set(e.stepId, s === undefined ? 0 : e.at - s);
    }
  }
  const byId = new Map<string, Definition['steps'][number]>();
  const index = new Map<string, number>();
  def.steps.forEach((s, i) => {
    byId.set(s.id, s);
    index.set(s.id, i);
  });
  const memo = new Map<string, Chain | null>();
  const best = (id: string): Chain | null => {
    if (memo.has(id)) return memo.get(id) ?? null;
    const step = byId.get(id);
    const dur = durations.get(id);
    const idx = index.get(id);
    if (step === undefined || dur === undefined || idx === undefined) {
      memo.set(id, null);
      return null;
    }
    let result: Chain = { total: dur, seq: [idx] };
    for (const need of step.needs) {
      const prev = best(need);
      if (prev === null) continue;
      const cand: Chain = { total: prev.total + dur, seq: prev.seq.concat([idx]) };
      if (better(cand, result)) result = cand;
    }
    memo.set(id, result);
    return result;
  };
  let winner: Chain | null = null;
  for (const s of def.steps) {
    const c = best(s.id);
    if (c !== null && (winner === null || better(c, winner))) winner = c;
  }
  if (winner === null) return [];
  return winner.seq.map((i) => def.steps[i].id);
}
