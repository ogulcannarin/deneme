import amqp from 'amqplib';

export interface Ticket { id: string; urgency: number; note: string }
export interface Taken extends Ticket { returned: boolean; done(): Promise<void>; putBack(): Promise<void> }

const RETURNED_HEADER = 'x-triage-returned';

function isUrgency(n: unknown): n is number {
  return typeof n === 'number' && Number.isInteger(n) && n >= 1 && n <= 5;
}

// Returns a valid ticket parsed from raw content, or null when the message is broken.
function parseTicket(raw: Buffer): Ticket | null {
  let data: unknown;
  try {
    data = JSON.parse(raw.toString('utf8'));
  } catch {
    return null;
  }
  if (typeof data !== 'object' || data === null || Array.isArray(data)) return null;
  const o = data as Record<string, unknown>;
  if (typeof o.id !== 'string' || o.id.length === 0) return null;
  if (!isUrgency(o.urgency)) return null;
  if (typeof o.note !== 'string') return null;
  return { id: o.id, urgency: o.urgency, note: o.note };
}

function wasReturned(m: amqp.GetMessage): boolean {
  const headers = m.properties.headers ?? {};
  return m.fields.redelivered === true || headers[RETURNED_HEADER] === true;
}

export class TriageLine {
  private conn: amqp.ChannelModel | null = null;
  private ch: amqp.Channel | null = null;
  private wch: amqp.Channel | null = null;
  private cch: amqp.ConfirmChannel | null = null;
  private readonly open = new Set<Taken>();
  private readonly queue: string;
  private readonly broken: string;

  constructor(private readonly amqpUrl: string, private readonly clinic: string) {
    this.queue = `triage.${clinic}`;
    this.broken = `triage.${clinic}.broken`;
  }

  async init(): Promise<void> {
    const conn = await amqp.connect(this.amqpUrl);
    conn.on('error', () => {});
    const setup = await conn.createChannel();
    setup.on('error', () => {});
    let failure: unknown = null;
    let failed = false;
    try {
      await setup.assertQueue(this.queue, { durable: true, arguments: { 'x-max-priority': 5 } });
      await setup.assertQueue(this.broken, { durable: true });
    } catch (e) {
      failed = true;
      failure = e;
    }
    await setup.close().catch(() => {});
    if (failed) {
      await conn.close().catch(() => {});
      throw failure;
    }
    const ch = await conn.createChannel();
    ch.on('error', () => {});
    const wch = await conn.createChannel();
    wch.on('error', () => {});
    const cch = await conn.createConfirmChannel();
    cch.on('error', () => {});
    this.conn = conn;
    this.ch = ch;
    this.wch = wch;
    this.cch = cch;
  }

  async register(ticket: Ticket): Promise<void> {
    const urgency = ticket.urgency;
    if (!isUrgency(urgency)) throw new RangeError('urgency 1-5 arasında tam sayı olmalı');
    const id = ticket.id;
    if (typeof id !== 'string' || id.length === 0) throw new RangeError('id boş olamaz');
    const note = ticket.note;
    if (typeof note !== 'string') throw new TypeError('note metin olmalı');
    const cch = this.requireCch();
    const body = Buffer.from(JSON.stringify({ id, urgency, note }), 'utf8');
    cch.sendToQueue(this.queue, body, {
      persistent: true,
      priority: urgency,
      contentType: 'application/json',
    });
    await cch.waitForConfirms();
  }

  async next(): Promise<Taken | null> {
    const ch = this.requireCh();
    for (;;) {
      const m = await ch.get(this.queue, { noAck: false });
      if (m === false) return null;
      const ticket = parseTicket(m.content);
      if (ticket === null) {
        const cch = this.requireCch();
        cch.sendToQueue(this.broken, m.content, { persistent: true });
        await cch.waitForConfirms();
        ch.ack(m);
        continue;
      }
      return this.makeTaken(m, ticket);
    }
  }

  async waiting(): Promise<number> {
    const wch = this.requireWch();
    const cch = this.requireCch();
    const drained: { msg: amqp.GetMessage; ticket: Ticket }[] = [];
    const brokenMsgs: amqp.GetMessage[] = [];
    for (;;) {
      const m = await wch.get(this.queue, { noAck: false });
      if (m === false) break;
      const ticket = parseTicket(m.content);
      if (ticket === null) {
        brokenMsgs.push(m);
      } else {
        drained.push({ msg: m, ticket });
      }
    }
    // Broken messages go to the broken queue unchanged (never requeued, to avoid looping).
    for (const m of brokenMsgs) {
      cch.sendToQueue(this.broken, m.content, { persistent: true });
    }
    // Re-publish valid tickets in drained order so their relative order is kept.
    for (const { msg, ticket } of drained) {
      cch.sendToQueue(this.queue, msg.content, {
        persistent: true,
        priority: ticket.urgency,
        contentType: 'application/json',
        headers: { [RETURNED_HEADER]: wasReturned(msg) },
      });
    }
    if (drained.length > 0 || brokenMsgs.length > 0) {
      await cch.waitForConfirms();
    }
    for (const m of brokenMsgs) {
      wch.ack(m);
    }
    for (const { msg } of drained) {
      wch.ack(msg);
    }
    return drained.length;
  }

  async close(): Promise<void> {
    this.open.clear();
    const channels: Array<amqp.Channel | amqp.ConfirmChannel | null> = [this.ch, this.wch, this.cch];
    for (const c of channels) {
      if (c !== null) await c.close().catch(() => {});
    }
    this.ch = null;
    this.wch = null;
    this.cch = null;
    if (this.conn !== null) {
      await this.conn.close().catch(() => {});
      this.conn = null;
    }
  }

  private makeTaken(m: amqp.GetMessage, t: Ticket): Taken {
    const taken: Taken = {
      id: t.id,
      urgency: t.urgency,
      note: t.note,
      returned: wasReturned(m),
      done: async () => {
        if (!this.open.has(taken)) throw new Error('Hasta zaten bitirildi ya da geri konuldu');
        this.open.delete(taken);
        this.requireCh().ack(m);
      },
      putBack: async () => {
        if (!this.open.has(taken)) throw new Error('Hasta zaten bitirildi ya da geri konuldu');
        this.open.delete(taken);
        this.requireCh().nack(m, false, true);
        taken.returned = true;
      },
    };
    this.open.add(taken);
    return taken;
  }

  private requireCh(): amqp.Channel {
    if (this.ch === null) throw new Error('init çağrılmadı ya da bağlantı kapandı');
    return this.ch;
  }

  private requireWch(): amqp.Channel {
    if (this.wch === null) throw new Error('init çağrılmadı ya da bağlantı kapandı');
    return this.wch;
  }

  private requireCch(): amqp.ConfirmChannel {
    if (this.cch === null) throw new Error('init çağrılmadı ya da bağlantı kapandı');
    return this.cch;
  }
}
