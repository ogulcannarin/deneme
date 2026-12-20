export class QueueNumbers {
  private last: number = 0;
  private priorityQueue: number[] = [];
  private ordinaryQueue: number[] = [];
  private desks: Map<number, number> = new Map<number, number>();

  take(priority?: boolean): number {
    this.last += 1;
    if (priority === true) {
      this.priorityQueue.push(this.last);
    } else {
      this.ordinaryQueue.push(this.last);
    }
    return this.last;
  }

  call(desk: number): number | null {
    let next: number | undefined;
    if (this.priorityQueue.length > 0) {
      next = this.priorityQueue.shift();
    } else if (this.ordinaryQueue.length > 0) {
      next = this.ordinaryQueue.shift();
    }
    if (next === undefined) {
      return null;
    }
    this.desks.set(desk, next);
    return next;
  }

  serving(desk: number): number | null {
    const current = this.desks.get(desk);
    return current === undefined ? null : current;
  }

  waiting(): number {
    return this.priorityQueue.length + this.ordinaryQueue.length;
  }
}
