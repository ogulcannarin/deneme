export interface HistoryEvent {
  seq: number;
  at: number;
  runId: string;
  type: string;
  stepId: string | null;
  attempt: number | null;
  reason: string | null;
}

export interface ReplayStep {
  state: string;
  attempts: number;
}

export interface ReplayRun {
  state: string;
  steps: Map<string, ReplayStep>;
}

const RUN_STATES = new Map<string, string>([
  ['run_started', 'running'],
  ['run_done', 'done'],
  ['run_failed', 'failed'],
  ['run_cancelled', 'cancelled'],
]);

const STEP_STATES = new Map<string, string>([
  ['step_ready', 'ready'],
  ['step_started', 'running'],
  ['step_done', 'done'],
  ['step_retry', 'ready'],
  ['step_failed', 'failed'],
  ['step_skipped', 'skipped'],
  ['step_cancelled', 'cancelled'],
]);

export class History {
  private readonly log: HistoryEvent[] = [];

  append(event: Omit<HistoryEvent, 'seq'>): HistoryEvent {
    const stored: HistoryEvent = {
      seq: this.log.length + 1,
      at: event.at,
      runId: event.runId,
      type: event.type,
      stepId: event.stepId,
      attempt: event.attempt,
      reason: event.reason,
    };
    this.log.push(stored);
    return stored;
  }

  events(runId?: string): HistoryEvent[] {
    const list = runId === undefined ? this.log : this.log.filter((e) => e.runId === runId);
    return list.map((e) => ({ ...e }));
  }

  replay(events: HistoryEvent[]): Map<string, ReplayRun> {
    const sorted = [...events].sort((a, b) => a.seq - b.seq);
    const runs = new Map<string, ReplayRun>();
    for (const e of sorted) {
      let run = runs.get(e.runId);
      if (run === undefined) {
        run = { state: 'running', steps: new Map<string, ReplayStep>() };
        runs.set(e.runId, run);
      }
      const runState = RUN_STATES.get(e.type);
      if (runState !== undefined) run.state = runState;
      if (e.stepId !== null) {
        let step = run.steps.get(e.stepId);
        if (step === undefined) {
          step = { state: 'waiting', attempts: 0 };
          run.steps.set(e.stepId, step);
        }
        const stepState = STEP_STATES.get(e.type);
        if (stepState !== undefined) step.state = stepState;
        if (e.type === 'step_started') step.attempts += 1;
      }
    }
    return runs;
  }
}
