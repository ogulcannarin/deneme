export class RingBuffer<T> {
  private readonly buf: (T | undefined)[];
  private readonly cap: number;
  private start = 0;
  private count = 0;

  constructor(capacity: number) {
    if (!(capacity >= 1)) {
      throw new RangeError("capacity must be at least 1");
    }
    this.cap = Math.floor(capacity);
    this.buf = new Array<T | undefined>(this.cap);
  }

  push(item: T): void {
    if (this.count < this.cap) {
      this.buf[(this.start + this.count) % this.cap] = item;
      this.count++;
    } else {
      this.buf[this.start] = item;
      this.start = (this.start + 1) % this.cap;
    }
  }

  get size(): number {
    return this.count;
  }

  toArray(): T[] {
    const result: T[] = [];
    for (let i = 0; i < this.count; i++) {
      result.push(this.buf[(this.start + i) % this.cap] as T);
    }
    return result;
  }
}
