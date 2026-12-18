export type Handler = (messageId: string, body: unknown) => void;

interface Envelope {
  topic: string;
  body: unknown;
}

interface PendingEvent {
  topic: string;
  messageId: string;
  body: unknown;
}

const OUTBOX_ATTEMPTS = 3;

export class MessageQueue {
  private readonly handlers = new Map<string, Handler[]>();
  private readonly messages = new Map<string, Envelope>();

  publish(topic: string, messageId: string, body: unknown): void {
    this.messages.set(messageId, { topic, body });
    this.deliver(topic, messageId, body);
  }

  redeliver(messageId: string): void {
    const envelope = this.messages.get(messageId);
    if (envelope === undefined) {
      throw new Error(`unknown message: ${messageId}`);
    }
    this.deliver(envelope.topic, messageId, envelope.body);
  }

  subscribe(topic: string, handler: Handler): void {
    const list = this.handlers.get(topic);
    if (list === undefined) {
      this.handlers.set(topic, [handler]);
    } else {
      list.push(handler);
    }
  }

  private deliver(topic: string, messageId: string, body: unknown): void {
    const list = this.handlers.get(topic) ?? [];
    for (const handler of [...list]) {
      handler(messageId, body);
    }
  }
}

export class Outbox {
  private readonly pending: PendingEvent[] = [];

  constructor(private readonly publishFn: (topic: string, messageId: string, body: unknown) => void) {}

  write(topic: string, messageId: string, body: unknown): void {
    if (this.pending.some((e) => e.messageId === messageId)) {
      return;
    }
    this.pending.push({ topic, messageId, body });
  }

  flush(): number {
    let published = 0;
    while (this.pending.length > 0) {
      const event = this.pending[0];
      if (event === undefined) {
        break;
      }
      let ok = false;
      for (let attempt = 1; attempt <= OUTBOX_ATTEMPTS && !ok; attempt += 1) {
        try {
          this.publishFn(event.topic, event.messageId, event.body);
          ok = true;
        } catch {
          ok = false;
        }
      }
      if (!ok) {
        throw new Error(`outbox publish failed for ${event.messageId}`);
      }
      this.pending.shift();
      published += 1;
    }
    return published;
  }

  pendingCount(): number {
    return this.pending.length;
  }
}
