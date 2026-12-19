import pg from 'pg';
import amqp from 'amqplib';

const EMAIL_PATTERN = /^[^@\s]+@[^@\s]+\.[^@\s]+$/;
const MAX_ATTEMPTS = 3;

export type OutboxMail = { id: number; to: string; subject: string; body: string };

export class MailOutbox {
  // Connections are created lazily by init(); typed loosely to keep the module independent of driver typings.
  private client: any = null;
  private conn: any = null;
  private channel: any = null;
  private ready: Promise<void> | null = null;

  constructor(private databaseUrl: string, private amqpUrl: string, private queue: string) {}

  async init(): Promise<void> {
    if (this.ready === null) {
      this.ready = this.doInit();
    }
    return this.ready;
  }

  private async doInit(): Promise<void> {
    const client = new pg.Client({ connectionString: this.databaseUrl });
    await client.connect();
    this.client = client;
    await client.query(
      'CREATE TABLE IF NOT EXISTS mail_outbox_mails (' +
        'id BIGSERIAL PRIMARY KEY, ' +
        'queue_name TEXT NOT NULL, ' +
        'to_address TEXT NOT NULL, ' +
        'subject TEXT NOT NULL, ' +
        'body TEXT NOT NULL, ' +
        'status TEXT NOT NULL, ' +
        'attempts INTEGER NOT NULL DEFAULT 0)'
    );
    const conn = await amqp.connect(this.amqpUrl);
    this.conn = conn;
    const channel = await conn.createConfirmChannel();
    this.channel = channel;
    await channel.assertQueue(this.queue, { durable: true });
  }

  private async publish(id: number): Promise<void> {
    const body = '{"id": ' + String(id) + '}';
    this.channel.sendToQueue(this.queue, Buffer.from(body), { persistent: true });
    await this.channel.waitForConfirms();
  }

  async enqueue(to: string, subject: string, body: string): Promise<number> {
    if (typeof to !== 'string' || !EMAIL_PATTERN.test(to)) {
      throw new RangeError('invalid e-mail address: ' + String(to));
    }
    await this.init();
    const r = await this.client.query(
      'INSERT INTO mail_outbox_mails (queue_name, to_address, subject, body, status, attempts) ' +
        "VALUES ($1, $2, $3, $4, 'queued', 0) RETURNING id",
      [this.queue, to, subject, body]
    );
    const id = Number(r.rows[0].id);
    await this.publish(id);
    return id;
  }

  async processNext(send: (m: OutboxMail) => Promise<void>): Promise<number | null> {
    await this.init();
    const msg = await this.channel.get(this.queue, { noAck: false });
    if (!msg) {
      return null;
    }
    let id: number;
    try {
      const payload = JSON.parse(msg.content.toString());
      id = Number(payload.id);
    } catch {
      this.channel.ack(msg);
      return null;
    }

    const r = await this.client.query(
      'SELECT to_address, subject, body, status, attempts FROM mail_outbox_mails WHERE id = $1',
      [id]
    );
    if (r.rows.length === 0) {
      this.channel.ack(msg);
      return id;
    }
    const row = r.rows[0];
    if (row.status === 'sent' || row.status === 'failed') {
      this.channel.ack(msg);
      return id;
    }

    let ok = true;
    try {
      await send({ id, to: row.to_address, subject: row.subject, body: row.body });
    } catch {
      ok = false;
    }

    const attempts = Number(row.attempts) + 1;
    if (ok) {
      await this.client.query(
        "UPDATE mail_outbox_mails SET status = 'sent', attempts = $2 WHERE id = $1",
        [id, attempts]
      );
    } else {
      const status = attempts >= MAX_ATTEMPTS ? 'failed' : 'queued';
      await this.client.query(
        'UPDATE mail_outbox_mails SET status = $2, attempts = $3 WHERE id = $1',
        [id, status, attempts]
      );
      if (status === 'queued') {
        // Publish the retry job before acknowledging the taken job, so it is never lost.
        await this.publish(id);
      }
    }

    this.channel.ack(msg);
    return id;
  }

  async status(id: number): Promise<{ status: 'queued' | 'sent' | 'failed'; attempts: number } | null> {
    await this.init();
    const r = await this.client.query(
      'SELECT status, attempts FROM mail_outbox_mails WHERE id = $1',
      [id]
    );
    if (r.rows.length === 0) {
      return null;
    }
    return {
      status: r.rows[0].status as 'queued' | 'sent' | 'failed',
      attempts: Number(r.rows[0].attempts),
    };
  }

  async stats(): Promise<{ queued: number; sent: number; failed: number }> {
    await this.init();
    const r = await this.client.query(
      'SELECT status, COUNT(*) AS n FROM mail_outbox_mails WHERE queue_name = $1 GROUP BY status',
      [this.queue]
    );
    const result = { queued: 0, sent: 0, failed: 0 };
    for (const row of r.rows) {
      const n = Number(row.n);
      if (row.status === 'queued') result.queued = n;
      else if (row.status === 'sent') result.sent = n;
      else if (row.status === 'failed') result.failed = n;
    }
    return result;
  }

  async close(): Promise<void> {
    const ready = this.ready;
    this.ready = null;
    if (ready !== null) {
      await ready.catch(() => undefined);
    }
    if (this.channel) {
      await this.channel.close().catch(() => undefined);
      this.channel = null;
    }
    if (this.conn) {
      await this.conn.close().catch(() => undefined);
      this.conn = null;
    }
    if (this.client) {
      await this.client.end().catch(() => undefined);
      this.client = null;
    }
  }
}
