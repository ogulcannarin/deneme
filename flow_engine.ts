import { evaluate } from './flow_expr';
import type { Value, Vars } from './flow_expr';
import { delayMs } from './flow_retry';
import type { RetryPolicy } from './flow_retry';
import type { Definition } from './flow_definition';
import { ReadyQueue } from './flow_queue';
import type { History } from './flow_history';

export interface Task {
  runId: string;
  stepId: string;
  attempt: number;
}

export interface RunView {
  id: string;
  definitionId: string;
  state: string;
  steps: { id: string; state: string; attempts: number; output: Value | Vars }[];
}

interface StepRt {
  id: string;
  needs: string[];
  when: string | null;
  priority: number;
  timeoutMs: number | null;
  retry: RetryPolicy;
  state: string;
  attempts: number;
  output: Value | Vars;
  startedAt: number;
}

interface RunRt {
  id: string;
  defId: string;
  input: Vars;
  state: string;
  steps: StepRt[];
  byId: Map<string, StepRt>;
}

function copyVars(v: Vars): Vars {
  const out: Vars = {};
  for (const k of Object.keys(v)) out[k] = copyValue(v[k]);
  return out;
}

function copyValue(v: Value | Vars): Value | Vars {
  if (v !== null && typeof v === 'object') return copyVars(v);
  return v;
}

function copyDefinition(d: Definition): Definition {
  return {
    id: d.id,
    steps: d.steps.map((s) => ({
      id: s.id,
      needs: s.needs.slice(),
      when: s.when,
      priority: s.priority,
      timeoutMs: s.timeoutMs,
      retry: { ...s.retry },
    })),
  };
}

export class Engine {
  private readonly defs = new Map<string, Definition>();
  private readonly history: History;
  private readonly queue = new ReadyQueue();
  private readonly runs = new Map<string, RunRt>();
  private readonly keys = new Map<string, string>();
  private runCounter = 0;
  private lastNow: number | null = null;

  constructor(definitions: Definition[], history: History) {
    this.history = history;
    for (const d of definitions) this.defs.set(d.id, copyDefinition(d));
  }

  start(definitionId: string, input: Vars, now: number, key?: string): string {
    this.advance(now);
    if (key !== undefined) {
      const existing = this.keys.get(key);
      if (existing !== undefined) return existing;
    }
    const def = this.defs.get(definitionId);
    if (def === undefined) throw new RangeError('unknown definition: ' + definitionId);
    this.runCounter++;
    const id = 'R' + String(this.runCounter).padStart(6, '0');
    const run: RunRt = {
      id: id,
      defId: definitionId,
      input: copyVars(input),
      state: 'running',
      steps: [],
      byId: new Map<string, StepRt>(),
    };
    for (const s of def.steps) {
      const st: StepRt = {
        id: s.id,
        needs: s.needs.slice(),
        when: s.when,
        priority: s.priority,
        timeoutMs: s.timeoutMs,
        retry: { ...s.retry },
        state: 'waiting',
        attempts: 0,
        output: null,
        startedAt: 0,
      };
      run.steps.push(st);
      run.byId.set(st.id, st);
    }
    this.runs.set(id, run);
    if (key !== undefined) this.keys.set(key, id);
    this.emit(id, 'run_started', now, null, null, null);
    this.settle(run, now);
    return id;
  }

  claim(now: number): Task | null {
    this.advance(now);
    this.expire(now);
    for (;;) {
      const item = this.queue.pop(now);
      if (item === null) return null;
      const run = this.runs.get(item.runId);
      const st = run === undefined ? undefined : run.byId.get(item.stepId);
      if (run === undefined || st === undefined || st.state !== 'ready') continue;
      st.state = 'running';
      st.attempts++;
      st.startedAt = now;
      this.emit(run.id, 'step_started', now, st.id, st.attempts, null);
      return { runId: run.id, stepId: st.id, attempt: st.attempts };
    }
  }

  complete(runId: string, stepId: string, attempt: number, output: Value | Vars, now: number): boolean {
    this.advance(now);
    const run = this.requireRun(runId);
    this.expire(now);
    const st = run.byId.get(stepId);
    if (st === undefined || st.state !== 'running' || st.attempts !== attempt) return false;
    st.state = 'done';
    st.output = copyValue(output);
    this.emit(run.id, 'step_done', now, st.id, attempt, null);
    this.settle(run, now);
    return true;
  }

  fail(runId: string, stepId: string, attempt: number, reason: string, now: number): boolean {
    this.advance(now);
    const run = this.requireRun(runId);
    this.expire(now);
    const st = run.byId.get(stepId);
    if (st === undefined || st.state !== 'running' || st.attempts !== attempt) return false;
    this.failAttempt(run, st, reason, now);
    return true;
  }

  cancel(runId: string, now: number): boolean {
    this.advance(now);
    const run = this.requireRun(runId);
    this.expire(now);
    if (run.state !== 'running') return false;
    this.close(run, 'cancelled', now);
    return true;
  }

  tick(now: number): number {
    this.advance(now);
    return this.expire(now);
  }

  run(runId: string): RunView {
    const run = this.requireRun(runId);
    return {
      id: run.id,
      definitionId: run.defId,
      state: run.state,
      steps: run.steps.map((st) => ({
        id: st.id,
        state: st.state,
        attempts: st.attempts,
        output: copyValue(st.output),
      })),
    };
  }

  private advance(now: number): void {
    if (this.lastNow !== null && now < this.lastNow) {
      throw new RangeError('now is earlier than a previous call');
    }
    this.lastNow = now;
  }

  private requireRun(runId: string): RunRt {
    const run = this.runs.get(runId);
    if (run === undefined) throw new RangeError('unknown run: ' + runId);
    return run;
  }

  private expire(now: number): number {
    const due: { run: RunRt; st: StepRt }[] = [];
    for (const run of this.runs.values()) {
      if (run.state !== 'running') continue;
      for (const st of run.steps) {
        if (st.state === 'running' && st.timeoutMs !== null && now - st.startedAt >= st.timeoutMs) {
          due.push({ run: run, st: st });
        }
      }
    }
    let count = 0;
    for (const item of due) {
      if (item.st.state !== 'running' || item.run.state !== 'running') continue;
      this.failAttempt(item.run, item.st, 'timeout', now);
      count++;
    }
    return count;
  }

  private failAttempt(run: RunRt, st: StepRt, reason: string, now: number): void {
    const attempt = st.attempts;
    const delay = delayMs(st.retry, attempt);
    if (delay !== null) {
      st.state = 'ready';
      this.queue.push({ runId: run.id, stepId: st.id, priority: st.priority, readyAt: now + delay });
      this.emit(run.id, 'step_retry', now, st.id, attempt, reason);
      return;
    }
    st.state = 'failed';
    this.emit(run.id, 'step_failed', now, st.id, attempt, reason);
    this.close(run, 'failed', now);
  }

  private close(run: RunRt, outcome: string, now: number): void {
    run.state = outcome;
    this.queue.remove(run.id);
    for (const st of run.steps) {
      if (st.state === 'waiting' || st.state === 'ready' || st.state === 'running') {
        st.state = 'cancelled';
        this.emit(run.id, 'step_cancelled', now, st.id, null, null);
      }
    }
    this.emit(run.id, outcome === 'failed' ? 'run_failed' : 'run_cancelled', now, null, null, null);
  }

  private settle(run: RunRt, now: number): void {
    let changed = true;
    while (changed && run.state === 'running') {
      changed = false;
      for (const st of run.steps) {
        if (run.state !== 'running') break;
        if (st.state !== 'waiting') continue;
        const deps: StepRt[] = [];
        let ready = true;
        for (const n of st.needs) {
          const d = run.byId.get(n);
          if (d === undefined || (d.state !== 'done' && d.state !== 'skipped')) ready = false;
          else deps.push(d);
        }
        if (!ready) continue;
        changed = true;
        if (deps.length > 0 && deps.every((d) => d.state === 'skipped')) {
          this.skip(run, st, now);
          continue;
        }
        const when = st.when;
        if (when === null) {
          this.makeReady(run, st, now);
          continue;
        }
        let verdict: unknown;
        try {
          verdict = evaluate(when, this.visibleVars(run));
        } catch {
          verdict = undefined;
        }
        if (typeof verdict !== 'boolean') {
          st.state = 'failed';
          this.emit(run.id, 'step_failed', now, st.id, 0, 'when');
          this.close(run, 'failed', now);
          break;
        }
        if (verdict) this.makeReady(run, st, now);
        else this.skip(run, st, now);
      }
    }
    if (run.state === 'running' && run.steps.every((s) => s.state === 'done' || s.state === 'skipped')) {
      run.state = 'done';
      this.emit(run.id, 'run_done', now, null, null, null);
    }
  }

  private visibleVars(run: RunRt): Vars {
    const steps: Vars = {};
    for (const st of run.steps) {
      steps[st.id] = { state: st.state, output: st.output };
    }
    return { input: run.input, steps: steps };
  }

  private makeReady(run: RunRt, st: StepRt, now: number): void {
    st.state = 'ready';
    this.queue.push({ runId: run.id, stepId: st.id, priority: st.priority, readyAt: now });
    this.emit(run.id, 'step_ready', now, st.id, null, null);
  }

  private skip(run: RunRt, st: StepRt, now: number): void {
    st.state = 'skipped';
    this.emit(run.id, 'step_skipped', now, st.id, null, null);
  }

  private emit(
    runId: string,
    type: string,
    at: number,
    stepId: string | null,
    attempt: number | null,
    reason: string | null,
  ): void {
    this.history.append({ at: at, runId: runId, type: type, stepId: stepId, attempt: attempt, reason: reason });
  }
}
