// @ts-ignore amqplib may ship without type declarations; it is used as untyped (any).
import amqp from 'amqplib';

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

const ERROR_HEADER = 'rpcError';

interface PendingCall {
  resolve: (value: string) => void;
  reject: (reason: Error) => void;
  timer: ReturnType<typeof setTimeout>;
}

export class RpcServer {
  private conn: any = null;
  private ch: any = null;
  private consumerTag: string | null = null;
  private inFlight: Set<Promise<void>> = new Set();

  constructor(
    private amqpUrl: string,
    private queue: string,
    private handler: (req: string) => Promise<string>
  ) {}

  async start(): Promise<void> {
    this.conn = await amqp.connect(this.amqpUrl);
    this.ch = await this.conn.createChannel();
    await this.ch.assertQueue(this.queue, { durable: false, exclusive: false, autoDelete: false });
    await this.ch.prefetch(10);
    const ok = await this.ch.consume(this.queue, (msg: any) => {
      this.onMessage(msg);
    });
    this.consumerTag = ok.consumerTag;
  }

  async stop(): Promise<void> {
    if (this.ch !== null && this.consumerTag !== null) {
      const tag = this.consumerTag;
      this.consumerTag = null;
      await this.ch.cancel(tag);
    }
    // Wait for in-progress handlers to finish and be acknowledged.
    await Promise.all(Array.from(this.inFlight));
    if (this.ch !== null) {
      const ch = this.ch;
      this.ch = null;
      await ch.close();
    }
    if (this.conn !== null) {
      const conn = this.conn;
      this.conn = null;
      await conn.close();
    }
  }

  private onMessage(msg: any): void {
    if (msg === null || msg === undefined) return;
    const p: Promise<void> = this.handle(msg);
    this.inFlight.add(p);
    void p.then(
      () => {
        this.inFlight.delete(p);
      },
      () => {
        this.inFlight.delete(p);
      }
    );
  }

  private async handle(msg: any): Promise<void> {
    const ch = this.ch;
    if (ch === null) return;
    const reqText: string = msg.content.toString();
    let content: string;
    let isError = false;
    try {
      content = await this.handler(reqText);
    } catch (e) {
      isError = true;
      content = e instanceof Error ? e.message : String(e);
    }
    const replyTo: string | undefined = msg.properties.replyTo;
    if (replyTo) {
      ch.sendToQueue(replyTo, Buffer.from(String(content)), {
        correlationId: msg.properties.correlationId,
        headers: isError ? { [ERROR_HEADER]: true } : {},
      });
    }
    ch.ack(msg);
  }
}

export class RpcClient {
  private conn: any = null;
  private ch: any = null;
  private replyQueue: string | null = null;
  private seq = 0;
  private pending: Map<string, PendingCall> = new Map();

  constructor(
    private amqpUrl: string,
    private queue: string,
    private timeoutMs: number
  ) {}

  async connect(): Promise<void> {
    this.conn = await amqp.connect(this.amqpUrl);
    this.ch = await this.conn.createChannel();
    const q = await this.ch.assertQueue('', { exclusive: true, autoDelete: true });
    this.replyQueue = q.queue;
    await this.ch.consume(
      q.queue,
      (msg: any) => {
        this.onReply(msg);
      },
      { noAck: true }
    );
  }

  call(req: string): Promise<string> {
    const ch = this.ch;
    const replyQueue = this.replyQueue;
    if (ch === null || replyQueue === null) {
      return Promise.reject(new Error('RpcClient is not connected'));
    }
    this.seq += 1;
    const id = String(this.seq);
    return new Promise<string>((resolve, reject) => {
      const timer = setTimeout(() => {
        this.pending.delete(id);
        reject(new RpcTimeoutError(`RPC call timed out after ${this.timeoutMs} ms`));
      }, this.timeoutMs);
      this.pending.set(id, { resolve, reject, timer });
      try {
        ch.sendToQueue(this.queue, Buffer.from(req), {
          correlationId: id,
          replyTo: replyQueue,
        });
      } catch (e) {
        clearTimeout(timer);
        this.pending.delete(id);
        reject(e instanceof Error ? e : new Error(String(e)));
      }
    });
  }

  async close(): Promise<void> {
    const pendingList = Array.from(this.pending.values());
    this.pending.clear();
    for (const p of pendingList) {
      clearTimeout(p.timer);
      p.reject(new Error('RpcClient closed before reply'));
    }
    if (this.ch !== null) {
      const ch = this.ch;
      this.ch = null;
      await ch.close();
    }
    if (this.conn !== null) {
      const conn = this.conn;
      this.conn = null;
      await conn.close();
    }
    this.replyQueue = null;
  }

  private onReply(msg: any): void {
    if (msg === null || msg === undefined) return;
    const id: string | undefined = msg.properties.correlationId;
    if (id === undefined) return;
    const p = this.pending.get(id);
    if (p === undefined) return;
    this.pending.delete(id);
    clearTimeout(p.timer);
    const text: string = msg.content.toString();
    const headers = msg.properties.headers || {};
    if (headers[ERROR_HEADER]) {
      p.reject(new RpcRemoteError(text));
    } else {
      p.resolve(text);
    }
  }
}
