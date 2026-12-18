interface StoredMessage {
  tag: number;
  body: string;
  redelivered: boolean;
}

export class MemoryQueue {
  private pending: StoredMessage[] = [];
  private inflight: Map<number, StoredMessage> = new Map();
  private nextTag: number = 1;

  publish(body: string): void {
    const message: StoredMessage = {
      tag: this.nextTag,
      body: body,
      redelivered: false,
    };
    this.nextTag += 1;
    this.pending.push(message);
  }

  get(): { tag: number; body: string; redelivered: boolean } | undefined {
    const message = this.pending.shift();
    if (message === undefined) {
      return undefined;
    }
    this.inflight.set(message.tag, message);
    return {
      tag: message.tag,
      body: message.body,
      redelivered: message.redelivered,
    };
  }

  ack(tag: number): void {
    if (!this.inflight.has(tag)) {
      throw new Error("unknown or already acknowledged tag: " + String(tag));
    }
    this.inflight.delete(tag);
  }

  nack(tag: number, requeue: boolean): void {
    const message = this.inflight.get(tag);
    if (message === undefined) {
      throw new Error("unknown or already acknowledged tag: " + String(tag));
    }
    this.inflight.delete(tag);
    if (requeue) {
      this.pending.unshift({
        tag: message.tag,
        body: message.body,
        redelivered: true,
      });
    }
  }

  size(): number {
    return this.pending.length;
  }
}
