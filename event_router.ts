import amqp from 'amqplib';

type Conn = Awaited<ReturnType<typeof amqp.connect>>;
type Ch = Awaited<ReturnType<Conn['createConfirmChannel']>>;

function matchFrom(pattern: string[], pi: number, key: string[], ki: number): boolean {
  if (pi === pattern.length) {
    return ki === key.length;
  }
  const p = pattern[pi];
  if (p === '#') {
    for (let j = ki; j <= key.length; j++) {
      if (matchFrom(pattern, pi + 1, key, j)) {
        return true;
      }
    }
    return false;
  }
  if (ki === key.length) {
    return false;
  }
  if (p === '*' || p === key[ki]) {
    return matchFrom(pattern, pi + 1, key, ki + 1);
  }
  return false;
}

/** AMQP topic matching: '*' matches exactly one word, '#' matches zero or more words. */
export function topicMatches(pattern: string, routingKey: string): boolean {
  return matchFrom(pattern.split('.'), 0, routingKey.split('.'), 0);
}

export class EventBus {
  private readonly amqpUrl: string;
  private readonly exchange: string;
  private conn: Conn | null = null;
  private ch: Ch | null = null;
  private readonly returned: Set<string> = new Set<string>();
  private counter = 0;

  constructor(amqpUrl: string, exchange: string) {
    this.amqpUrl = amqpUrl;
    this.exchange = exchange;
  }

  private requireChannel(): Ch {
    if (this.ch === null) {
      throw new Error('EventBus is not initialized; call init() first');
    }
    return this.ch;
  }

  private nextId(): string {
    this.counter += 1;
    return `${Date.now()}-${this.counter}-${Math.random().toString(36).slice(2)}`;
  }

  async init(): Promise<void> {
    if (this.ch !== null) {
      return;
    }
    const conn = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const ch = await conn.createConfirmChannel();
    this.ch = ch;
    ch.on('return', (msg) => {
      const id = msg.properties.messageId;
      if (typeof id === 'string') {
        this.returned.add(id);
      }
    });
    await ch.assertExchange(this.exchange, 'topic', { durable: true });
  }

  async subscribe(queue: string, patterns: string[]): Promise<void> {
    const ch = this.requireChannel();
    await ch.assertQueue(queue, { durable: true });
    for (const pattern of patterns) {
      await ch.bindQueue(queue, this.exchange, pattern);
    }
  }

  async publish(routingKey: string, payload: unknown): Promise<boolean> {
    const ch = this.requireChannel();
    const json = JSON.stringify(payload);
    const body = Buffer.from(json === undefined ? 'null' : json, 'utf8');
    const id = this.nextId();
    return new Promise<boolean>((resolve, reject) => {
      ch.publish(
        this.exchange,
        routingKey,
        body,
        {
          persistent: true,
          mandatory: true,
          contentType: 'application/json',
          messageId: id,
        },
        (err) => {
          const wasReturned = this.returned.delete(id);
          if (err) {
            reject(err);
          } else {
            resolve(!wasReturned);
          }
        },
      );
    });
  }

  async pull(queue: string, max: number): Promise<{ routingKey: string; payload: unknown }[]> {
    const ch = this.requireChannel();
    const result: { routingKey: string; payload: unknown }[] = [];
    let remaining = Math.floor(max);
    while (remaining > 0) {
      const msg = await ch.get(queue, { noAck: false });
      if (msg === false) {
        break;
      }
      result.push({
        routingKey: msg.fields.routingKey,
        payload: JSON.parse(msg.content.toString('utf8')) as unknown,
      });
      ch.ack(msg);
      remaining -= 1;
    }
    return result;
  }

  async close(): Promise<void> {
    const ch = this.ch;
    const conn = this.conn;
    this.ch = null;
    this.conn = null;
    if (ch !== null) {
      await ch.close();
    }
    if (conn !== null) {
      await conn.close();
    }
  }
}
