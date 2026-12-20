import amqp from 'amqplib';

export class UnknownMember extends Error {}

export interface ChatMessage { room: string | null; from: string; text: string }

interface Msg { content: Buffer; fields: { routingKey: string }; properties: Record<string, unknown> }

interface Ch {
  on(ev: string, f: (e: unknown) => void): void;
  assertQueue(q: string, o: object): Promise<unknown>;
  assertExchange(e: string, t: string, o: object): Promise<unknown>;
  bindQueue(q: string, e: string, k: string): Promise<unknown>;
  unbindQueue(q: string, e: string, k: string): Promise<unknown>;
  checkQueue(q: string): Promise<unknown>;
  publish(e: string, k: string, c: Buffer, o?: object): boolean;
  sendToQueue(q: string, c: Buffer, o?: object): boolean;
  waitForConfirms(): Promise<void>;
  get(q: string, o: object): Promise<Msg | false>;
  ack(m: Msg): void;
  close(): Promise<void>;
}

interface Conn {
  on(ev: string, f: (e: unknown) => void): void;
  createConfirmChannel(): Promise<Ch>;
  createChannel(): Promise<Ch>;
  close(): Promise<void>;
}

function queueOf(name: string): string {
  return 'm:' + name;
}

function exchangeOf(room: string): string {
  return 'r:' + room;
}

async function connectRaw(url: string): Promise<Conn> {
  const conn = (await amqp.connect(url)) as unknown as Conn;
  conn.on('error', () => {});
  return conn;
}

async function closeQuiet(x: { close(): Promise<void> }): Promise<void> {
  try {
    await x.close();
  } catch {
    // already closed
  }
}

async function memberExists(conn: Conn, name: string): Promise<boolean> {
  const ch = await conn.createChannel();
  ch.on('error', () => {});
  try {
    await ch.checkQueue(queueOf(name));
    return true;
  } catch {
    return false;
  } finally {
    await closeQuiet(ch);
  }
}

function encode(m: ChatMessage): Buffer {
  return Buffer.from(JSON.stringify(m), 'utf8');
}

export class ChatMember {
  private readonly url: string;
  private readonly name: string;
  private conn: Conn | null = null;
  private ch: Ch | null = null;

  constructor(amqpUrl: string, name: string) {
    this.url = amqpUrl;
    this.name = name;
  }

  // Runs fn on the connected channel, or on a temporary connection when disconnected.
  private async run<T>(fn: (ch: Ch, conn: Conn) => Promise<T>): Promise<T> {
    if (this.conn && this.ch) {
      return fn(this.ch, this.conn);
    }
    const conn = await connectRaw(this.url);
    try {
      const ch = await conn.createConfirmChannel();
      ch.on('error', () => {});
      return await fn(ch, conn);
    } finally {
      await closeQuiet(conn);
    }
  }

  async connect(): Promise<void> {
    if (this.conn && this.ch) return;
    const conn = await connectRaw(this.url);
    const ch = await conn.createConfirmChannel();
    ch.on('error', () => {});
    await ch.assertQueue(queueOf(this.name), { durable: true });
    this.conn = conn;
    this.ch = ch;
  }

  async disconnect(): Promise<void> {
    const conn = this.conn;
    const ch = this.ch;
    this.conn = null;
    this.ch = null;
    if (ch) await closeQuiet(ch);
    if (conn) await closeQuiet(conn);
  }

  async join(room: string): Promise<void> {
    await this.run(async (ch, conn) => {
      if (!(await memberExists(conn, this.name))) throw new UnknownMember(this.name);
      const ex = exchangeOf(room);
      await ch.assertExchange(ex, 'fanout', { durable: true });
      await ch.bindQueue(queueOf(this.name), ex, '');
    });
  }

  async leave(room: string): Promise<void> {
    await this.run(async (ch, conn) => {
      if (!(await memberExists(conn, this.name))) return;
      const ex = exchangeOf(room);
      await ch.assertExchange(ex, 'fanout', { durable: true });
      await ch.unbindQueue(queueOf(this.name), ex, '');
    });
  }

  async say(room: string, text: string): Promise<void> {
    await this.run(async (ch) => {
      const ex = exchangeOf(room);
      await ch.assertExchange(ex, 'fanout', { durable: true });
      ch.publish(ex, '', encode({ room, from: this.name, text }), { persistent: true });
      await ch.waitForConfirms();
    });
  }

  async whisper(to: string, text: string): Promise<void> {
    await this.run(async (ch, conn) => {
      if (!(await memberExists(conn, to))) throw new UnknownMember(to);
      ch.sendToQueue(queueOf(to), encode({ room: null, from: this.name, text }), { persistent: true });
      await ch.waitForConfirms();
    });
  }

  async inbox(): Promise<ChatMessage[]> {
    return this.run(async (ch, conn) => {
      if (!(await memberExists(conn, this.name))) throw new UnknownMember(this.name);
      const out: ChatMessage[] = [];
      for (;;) {
        const m = await ch.get(queueOf(this.name), { noAck: false });
        if (m === false) break;
        ch.ack(m);
        const d = JSON.parse(m.content.toString('utf8')) as ChatMessage;
        // The broker also delivers a sender's own room messages to them; drop those.
        if (d.room !== null && d.from === this.name) continue;
        out.push(d);
      }
      return out;
    });
  }
}
