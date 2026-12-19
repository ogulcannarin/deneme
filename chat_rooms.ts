// @ts-ignore
import amqp from 'amqplib';

export class UnknownMember extends Error {}

export interface ChatMessage {
  room: string | null;
  from: string;
  text: string;
}

const MEMBER_PREFIX = 'chat.member.';
const ROOM_PREFIX = 'chat.room.';

function memberQueue(name: string): string {
  return MEMBER_PREFIX + name;
}

function roomExchange(room: string): string {
  return ROOM_PREFIX + room;
}

function encode(msg: ChatMessage): Buffer {
  return Buffer.from(JSON.stringify(msg), 'utf8');
}

function decode(content: Buffer): ChatMessage {
  const parsed = JSON.parse(content.toString('utf8')) as ChatMessage;
  return { room: parsed.room, from: parsed.from, text: parsed.text };
}

async function safeClose(obj: any): Promise<void> {
  try {
    await obj.close();
  } catch {
    // already closed
  }
}

/** Returns true if the member's queue exists. Uses its own channel, since a failed check closes it. */
async function memberExists(conn: any, name: string): Promise<boolean> {
  const ch = await conn.createChannel();
  try {
    await ch.checkQueue(memberQueue(name));
    return true;
  } catch {
    return false;
  } finally {
    await safeClose(ch);
  }
}

export class ChatMember {
  private readonly url: string;
  private readonly name: string;
  private conn: any = null;

  constructor(amqpUrl: string, name: string) {
    this.url = amqpUrl;
    this.name = name;
  }

  /** Runs fn on the open connection, or on a temporary one if disconnected. */
  private async withConn<T>(fn: (conn: any) => Promise<T>): Promise<T> {
    if (this.conn) {
      return fn(this.conn);
    }
    const c = await amqp.connect(this.url);
    c.on('error', () => {});
    try {
      return await fn(c);
    } finally {
      await safeClose(c);
    }
  }

  async connect(): Promise<void> {
    if (this.conn) {
      return;
    }
    const c = await amqp.connect(this.url);
    c.on('error', () => {});
    try {
      const ch = await c.createChannel();
      await ch.assertQueue(memberQueue(this.name), { durable: true });
      await safeClose(ch);
    } catch (err) {
      await safeClose(c);
      throw err;
    }
    this.conn = c;
  }

  async disconnect(): Promise<void> {
    const c = this.conn;
    this.conn = null;
    if (c) {
      await safeClose(c);
    }
  }

  async join(room: string): Promise<void> {
    await this.withConn(async (c) => {
      if (!(await memberExists(c, this.name))) {
        throw new UnknownMember(this.name);
      }
      const ch = await c.createChannel();
      try {
        const ex = roomExchange(room);
        await ch.assertExchange(ex, 'fanout', { durable: true });
        await ch.bindQueue(memberQueue(this.name), ex, '');
      } finally {
        await safeClose(ch);
      }
    });
  }

  async leave(room: string): Promise<void> {
    await this.withConn(async (c) => {
      if (!(await memberExists(c, this.name))) {
        return;
      }
      const ch = await c.createChannel();
      try {
        const ex = roomExchange(room);
        await ch.assertExchange(ex, 'fanout', { durable: true });
        await ch.unbindQueue(memberQueue(this.name), ex, '');
      } catch {
        // not joined: nothing to do
      } finally {
        await safeClose(ch);
      }
    });
  }

  async say(room: string, text: string): Promise<void> {
    const body = encode({ room, from: this.name, text });
    await this.withConn(async (c) => {
      const ch = await c.createConfirmChannel();
      try {
        const ex = roomExchange(room);
        await ch.assertExchange(ex, 'fanout', { durable: true });
        ch.publish(ex, '', body, { persistent: true });
        await ch.waitForConfirms();
      } finally {
        await safeClose(ch);
      }
    });
  }

  async whisper(to: string, text: string): Promise<void> {
    const body = encode({ room: null, from: this.name, text });
    await this.withConn(async (c) => {
      if (!(await memberExists(c, to))) {
        throw new UnknownMember(to);
      }
      const ch = await c.createConfirmChannel();
      try {
        ch.publish('', memberQueue(to), body, { persistent: true });
        await ch.waitForConfirms();
      } finally {
        await safeClose(ch);
      }
    });
  }

  async inbox(): Promise<ChatMessage[]> {
    return this.withConn(async (c) => {
      if (!(await memberExists(c, this.name))) {
        throw new UnknownMember(this.name);
      }
      const ch = await c.createChannel();
      const out: ChatMessage[] = [];
      try {
        const q = memberQueue(this.name);
        for (;;) {
          const msg = await ch.get(q, { noAck: false });
          if (msg === false) {
            break;
          }
          ch.ack(msg);
          const m = decode(msg.content);
          // a sender never gets its own room message back
          if (m.room !== null && m.from === this.name) {
            continue;
          }
          out.push(m);
        }
      } finally {
        await safeClose(ch);
      }
      return out;
    });
  }
}
