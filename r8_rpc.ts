import amqp from 'amqplib';

interface AmqpMsg {
  content: Buffer;
  properties: {
    correlationId?: string;
    replyTo?: string;
    headers?: Record<string, unknown>;
  };
}

interface AmqpChannel {
  assertQueue(q: string, opts?: Record<string, unknown>): Promise<{ queue: string }>;
  consume(
    q: string,
    cb: (m: AmqpMsg | null) => void,
    opts?: Record<string, unknown>
  ): Promise<{ consumerTag: string }>;
  sendToQueue(q: string, content: Buffer, opts?: Record<string, unknown>): boolean;
  ack(m: AmqpMsg): void;
  close(): Promise<void>;
}

interface AmqpConn {
  createChannel(): Promise<AmqpChannel>;
  close(): Promise<void>;
}

export class RpcTimeoutError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'RpcTimeoutError';
  }
}

export class RpcRemoteError extends Error {
  constructor(message: string) {
    super(message);
    this.name = 'RpcRemoteError';
  }
}

interface Pending {
  resolve: (v: string) => void;
  reject: (e: Error) => void;
  timer: ReturnType<typeof setTimeout>;
}

let idCounter = 0;

function newId(): string {
  idCounter += 1;
  return String(idCounter) + '-' + Math.random().toString(36).slice(2);
}

export class RpcServer {
  private conn: AmqpConn | undefined;
  private ch: AmqpChannel | undefined;

  constructor(
    private amqpUrl: string,
    private queue: string,
    private handler: (req: string) => Promise<string>
  ) {}

  async start(): Promise<void> {
    const conn = (await amqp.connect(this.amqpUrl)) as unknown as AmqpConn;
    this.conn = conn;
    const ch = await conn.createChannel();
    this.ch = ch;
    await ch.assertQueue(this.queue, { durable: false });
    await ch.consume(
      this.queue,
      (msg) => {
        if (msg === null) return;
        void this.handle(msg);
      },
      { noAck: false }
    );
  }

  private async handle(msg: AmqpMsg): Promise<void> {
    const ch = this.ch;
    if (!ch) return;
    const correlationId = msg.properties.correlationId;
    const replyTo = msg.properties.replyTo;
    let body: string;
    let headers: Record<string, unknown> = {};
    try {
      body = await this.handler(msg.content.toString('utf8'));
    } catch (e) {
      body = e instanceof Error ? e.message : String(e);
      headers = { error: true };
    }
    if (replyTo !== undefined) {
      try {
        ch.sendToQueue(replyTo, Buffer.from(body, 'utf8'), { correlationId, headers });
      } catch {
        // ignore reply failures (channel closed)
      }
    }
    try {
      ch.ack(msg);
    } catch {
      // ignore ack failures (channel closed)
    }
  }

  async stop(): Promise<void> {
    const ch = this.ch;
    const conn = this.conn;
    this.ch = undefined;
    this.conn = undefined;
    if (ch) await ch.close();
    if (conn) await conn.close();
  }
}

export class RpcClient {
  private conn: AmqpConn | undefined;
  private ch: AmqpChannel | undefined;
  private replyQueue: string | undefined;
  private pending = new Map<string, Pending>();

  constructor(
    private amqpUrl: string,
    private queue: string,
    private timeoutMs: number
  ) {}

  async connect(): Promise<void> {
    const conn = (await amqp.connect(this.amqpUrl)) as unknown as AmqpConn;
    this.conn = conn;
    const ch = await conn.createChannel();
    this.ch = ch;
    await ch.assertQueue(this.queue, { durable: false });
    const reply = await ch.assertQueue('', { exclusive: true });
    this.replyQueue = reply.queue;
    await ch.consume(
      reply.queue,
      (msg) => {
        if (msg === null) return;
        this.onReply(msg);
      },
      { noAck: true }
    );
  }

  private onReply(msg: AmqpMsg): void {
    const id = msg.properties.correlationId;
    if (id === undefined) return;
    const p = this.pending.get(id);
    if (!p) return;
    this.pending.delete(id);
    clearTimeout(p.timer);
    const text = msg.content.toString('utf8');
    if (msg.properties.headers && msg.properties.headers['error'] === true) {
      p.reject(new RpcRemoteError(text));
    } else {
      p.resolve(text);
    }
  }

  call(req: string): Promise<string> {
    const ch = this.ch;
    const replyQueue = this.replyQueue;
    if (!ch || replyQueue === undefined) {
      return Promise.reject(new Error('RpcClient not connected'));
    }
    return new Promise<string>((resolve, reject) => {
      const id = newId();
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new RpcTimeoutError('RPC call timed out after ' + String(this.timeoutMs) + ' ms'));
      }, this.timeoutMs);
      this.pending.set(id, { resolve, reject, timer });
      try {
        ch.sendToQueue(this.queue, Buffer.from(req, 'utf8'), {
          correlationId: id,
          replyTo: replyQueue,
        });
      } catch (e) {
        this.pending.delete(id);
        clearTimeout(timer);
        reject(e instanceof Error ? e : new Error(String(e)));
      }
    });
  }

  async close(): Promise<void> {
    const ch = this.ch;
    const conn = this.conn;
    this.ch = undefined;
    this.conn = undefined;
    this.replyQueue = undefined;
    if (ch) await ch.close();
    if (conn) await conn.close();
  }
}
