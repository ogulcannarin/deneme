export interface QueueItem {
  runId: string;
  stepId: string;
  priority: number;
  readyAt: number;
}

interface Entry extends QueueItem {
  seq: number;
}

export class ReadyQueue {
  private items: Entry[] = [];
  private counter = 0;

  push(item: QueueItem): void {
    this.items = this.items.filter((e) => !(e.runId === item.runId && e.stepId === item.stepId));
    this.items.push({
      runId: item.runId,
      stepId: item.stepId,
      priority: item.priority,
      readyAt: item.readyAt,
      seq: this.counter,
    });
    this.counter++;
  }

  pop(now: number): QueueItem | null {
    let bestIdx = -1;
    for (let i = 0; i < this.items.length; i++) {
      const e = this.items[i];
      if (e.readyAt > now) continue;
      if (bestIdx < 0) {
        bestIdx = i;
        continue;
      }
      const b = this.items[bestIdx];
      if (
        e.priority > b.priority ||
        (e.priority === b.priority &&
          (e.readyAt < b.readyAt || (e.readyAt === b.readyAt && e.seq < b.seq)))
      ) {
        bestIdx = i;
      }
    }
    if (bestIdx < 0) return null;
    const removed = this.items.splice(bestIdx, 1)[0];
    return {
      runId: removed.runId,
      stepId: removed.stepId,
      priority: removed.priority,
      readyAt: removed.readyAt,
    };
  }

  remove(runId: string): number {
    const before = this.items.length;
    this.items = this.items.filter((e) => e.runId !== runId);
    return before - this.items.length;
  }

  size(): number {
    return this.items.length;
  }

  nextAt(): number | null {
    let min: number | null = null;
    for (const e of this.items) {
      if (min === null || e.readyAt < min) min = e.readyAt;
    }
    return min;
  }
}
