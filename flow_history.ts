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

export class History {
  private log: HistoryEvent[] = [];
  private nextSeq = 1;

  append(event: Omit<HistoryEvent, 'seq'>): HistoryEvent {
    const e: HistoryEvent = {
      seq: this.nextSeq,
      at: event.at,
      runId: event.runId,
      type: event.type,
      stepId: event.stepId,
      attempt: event.attempt,
      reason: event.reason,
    };
    this.nextSeq++;
    this.log.push(e);
    return { ...e };
  }

  events(runId?: string): HistoryEvent[] {
    const src = runId === undefined ? this.log : this.log.filter((e) => e.runId === runId);
    return src.map((e) => ({ ...e }));
  }
}

export function replay(events: HistoryEvent[]): Map<string, ReplayRun> {
  const sorted = events.slice().sort((a, b) => a.seq - b.seq);
  const runs = new Map<string, ReplayRun>();
  for (const e of sorted) {
    let run = runs.get(e.runId);
    if (run === undefined) {
      run = { state: 'running', steps: new Map<string, ReplayStep>() };
      runs.set(e.runId, run);
    }
    if (e.type === 'run_started') run.state = 'running';
    else if (e.type === 'run_done') run.state = 'done';
    else if (e.type === 'run_failed') run.state = 'failed';
    else if (e.type === 'run_cancelled') run.state = 'cancelled';
    if (e.stepId !== null) {
      let st = run.steps.get(e.stepId);
      if (st === undefined) {
        st = { state: 'waiting', attempts: 0 };
        run.steps.set(e.stepId, st);
      }
      if (e.type === 'step_ready') st.state = 'ready';
      else if (e.type === 'step_started') {
        st.state = 'running';
        st.attempts++;
      } else if (e.type === 'step_done') st.state = 'done';
      else if (e.type === 'step_retry') st.state = 'ready';
      else if (e.type === 'step_failed') st.state = 'failed';
      else if (e.type === 'step_skipped') st.state = 'skipped';
      else if (e.type === 'step_cancelled') st.state = 'cancelled';
    }
  }
  return runs;
}
