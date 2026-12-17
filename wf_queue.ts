export interface QueueItem {
  runId: string;
  stepId: string;
  priority: number;
  readyAt: number;
}

interface Entry {
  item: QueueItem;
  order: number;
}

export class ReadyQueue {
  private entries: Entry[] = [];
  private counter = 0;

  push(item: QueueItem): void {
    const copy: QueueItem = {
      runId: item.runId,
      stepId: item.stepId,
      priority: item.priority,
      readyAt: item.readyAt,
    };
    this.entries = this.entries.filter(
      (e) => !(e.item.runId === item.runId && e.item.stepId === item.stepId),
    );
    this.counter += 1;
    this.entries.push({ item: copy, order: this.counter });
  }

  pop(now: number): QueueItem | null {
    let best = -1;
    for (let i = 0; i < this.entries.length; i++) {
      const e = this.entries[i] as Entry;
      if (e.item.readyAt > now) continue;
      if (best < 0) {
        best = i;
        continue;
      }
      const b = this.entries[best] as Entry;
      if (e.item.priority !== b.item.priority) {
        if (e.item.priority > b.item.priority) best = i;
        continue;
      }
      if (e.item.readyAt !== b.item.readyAt) {
        if (e.item.readyAt < b.item.readyAt) best = i;
        continue;
      }
      if (e.order < b.order) best = i;
    }
    if (best < 0) return null;
    const removed = this.entries.splice(best, 1);
    const chosen = removed[0];
    if (chosen === undefined) return null;
    return { ...chosen.item };
  }

  remove(runId: string): number {
    const before = this.entries.length;
    this.entries = this.entries.filter((e) => e.item.runId !== runId);
    return before - this.entries.length;
  }

  size(): number {
    return this.entries.length;
  }

  nextAt(): number | null {
    let min: number | null = null;
    for (const e of this.entries) {
      if (min === null || e.item.readyAt < min) min = e.item.readyAt;
    }
    return min;
  }
}
