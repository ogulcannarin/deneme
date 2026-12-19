import pg from 'pg';

export type BookingProblem = 'unknown_room' | 'too_many_people' | 'overlap' | 'invalid';

export class BookingError extends Error {
  readonly code: BookingProblem;
  constructor(code: BookingProblem) {
    super(code);
    this.name = 'BookingError';
    this.code = code;
  }
}

export interface Booking {
  id: number;
  room: string;
  start: number;
  end: number;
  people: number;
  who: string;
}

function isInt(n: unknown): n is number {
  return typeof n === 'number' && Number.isInteger(n);
}

function checkPeriod(start: unknown, end: unknown): void {
  if (!isInt(start) || !isInt(end) || !(end > start)) {
    throw new BookingError('invalid');
  }
}

const ROOMS = 'room_booking_rooms';
const BOOKINGS = 'room_booking_bookings';

export class RoomBooking {
  private readonly pool: pg.Pool;
  private readonly office: string;

  constructor(databaseUrl: string, office: string) {
    this.office = office;
    this.pool = new pg.Pool({ connectionString: databaseUrl, max: 4 });
    this.pool.on('error', () => {
      // idle client errors are surfaced by the next operation
    });
  }

  async init(): Promise<void> {
    await this.inTx(async (c) => {
      await c.query('SELECT pg_advisory_xact_lock(7001)');
      await c.query(
        `CREATE TABLE IF NOT EXISTS ${ROOMS} (
           office text NOT NULL,
           name text NOT NULL,
           seats integer NOT NULL,
           PRIMARY KEY (office, name)
         )`
      );
      await c.query(
        `CREATE TABLE IF NOT EXISTS ${BOOKINGS} (
           id serial PRIMARY KEY,
           office text NOT NULL,
           room text NOT NULL,
           start_at double precision NOT NULL,
           end_at double precision NOT NULL,
           people integer NOT NULL,
           who text NOT NULL
         )`
      );
    });
  }

  async setRoom(room: string, seats: number): Promise<void> {
    if (!isInt(seats) || seats < 1) {
      throw new BookingError('invalid');
    }
    await this.pool.query(
      `INSERT INTO ${ROOMS} (office, name, seats) VALUES ($1, $2, $3)
       ON CONFLICT (office, name) DO UPDATE SET seats = EXCLUDED.seats`,
      [this.office, room, seats]
    );
  }

  async book(room: string, start: number, end: number, people: number, who: string): Promise<number> {
    checkPeriod(start, end);
    if (!isInt(people) || people < 1) {
      throw new BookingError('invalid');
    }
    return this.inTx(async (c) => {
      await this.lockRoom(c, room);
      const r = await c.query<{ seats: number }>(
        `SELECT seats FROM ${ROOMS} WHERE office = $1 AND name = $2`,
        [this.office, room]
      );
      if (r.rows.length === 0) {
        throw new BookingError('unknown_room');
      }
      if (people > r.rows[0].seats) {
        throw new BookingError('too_many_people');
      }
      if (await this.hasOverlap(c, room, start, end, null)) {
        throw new BookingError('overlap');
      }
      const ins = await c.query<{ id: number }>(
        `INSERT INTO ${BOOKINGS} (office, room, start_at, end_at, people, who)
         VALUES ($1, $2, $3, $4, $5, $6) RETURNING id`,
        [this.office, room, start, end, people, who]
      );
      return Number(ins.rows[0].id);
    });
  }

  async reschedule(id: number, start: number, end: number): Promise<boolean> {
    checkPeriod(start, end);
    if (!isInt(id)) {
      return false;
    }
    const found = await this.pool.query<{ room: string }>(
      `SELECT room FROM ${BOOKINGS} WHERE office = $1 AND id = $2`,
      [this.office, id]
    );
    if (found.rows.length === 0) {
      return false;
    }
    const room = found.rows[0].room;
    return this.inTx(async (c) => {
      await this.lockRoom(c, room);
      const cur = await c.query<{ room: string }>(
        `SELECT room FROM ${BOOKINGS} WHERE office = $1 AND id = $2 FOR UPDATE`,
        [this.office, id]
      );
      if (cur.rows.length === 0) {
        return false;
      }
      if (await this.hasOverlap(c, room, start, end, id)) {
        throw new BookingError('overlap');
      }
      await c.query(
        `UPDATE ${BOOKINGS} SET start_at = $3, end_at = $4 WHERE office = $1 AND id = $2`,
        [this.office, id, start, end]
      );
      return true;
    });
  }

  async cancel(id: number): Promise<boolean> {
    if (!isInt(id)) {
      return false;
    }
    const r = await this.pool.query<{ id: number }>(
      `DELETE FROM ${BOOKINGS} WHERE office = $1 AND id = $2 RETURNING id`,
      [this.office, id]
    );
    return r.rows.length > 0;
  }

  async freeRooms(start: number, end: number, people: number): Promise<string[]> {
    checkPeriod(start, end);
    if (!isInt(people) || people < 1) {
      throw new BookingError('invalid');
    }
    const r = await this.pool.query<{ name: string }>(
      `SELECT r.name FROM ${ROOMS} r
       WHERE r.office = $1 AND r.seats >= $2
         AND NOT EXISTS (
           SELECT 1 FROM ${BOOKINGS} b
           WHERE b.office = r.office AND b.room = r.name
             AND b.start_at < $4 AND b.end_at > $3
         )
       ORDER BY r.seats, r.name`,
      [this.office, people, start, end]
    );
    return r.rows.map((row) => row.name);
  }

  async agenda(room: string, from: number, to: number): Promise<Booking[]> {
    const exists = await this.pool.query(
      `SELECT 1 FROM ${ROOMS} WHERE office = $1 AND name = $2`,
      [this.office, room]
    );
    if (exists.rows.length === 0) {
      throw new BookingError('unknown_room');
    }
    const r = await this.pool.query<{
      id: number;
      room: string;
      start_at: number;
      end_at: number;
      people: number;
      who: string;
    }>(
      `SELECT id, room, start_at, end_at, people, who FROM ${BOOKINGS}
       WHERE office = $1 AND room = $2 AND start_at < $4 AND end_at > $3
       ORDER BY start_at, id`,
      [this.office, room, from, to]
    );
    return r.rows.map((row) => ({
      id: Number(row.id),
      room: row.room,
      start: Number(row.start_at),
      end: Number(row.end_at),
      people: Number(row.people),
      who: row.who,
    }));
  }

  async close(): Promise<void> {
    await this.pool.end();
  }

  private async lockRoom(c: pg.PoolClient, room: string): Promise<void> {
    await c.query('SELECT pg_advisory_xact_lock(hashtext($1), hashtext($2))', [this.office, room]);
  }

  private async hasOverlap(
    c: pg.PoolClient,
    room: string,
    start: number,
    end: number,
    excludeId: number | null
  ): Promise<boolean> {
    const r = await c.query(
      `SELECT 1 FROM ${BOOKINGS}
       WHERE office = $1 AND room = $2 AND start_at < $4 AND end_at > $3
         AND ($5::integer IS NULL OR id <> $5::integer)
       LIMIT 1`,
      [this.office, room, start, end, excludeId]
    );
    return r.rows.length > 0;
  }

  private async inTx<T>(fn: (c: pg.PoolClient) => Promise<T>): Promise<T> {
    const c = await this.pool.connect();
    let broken = false;
    try {
      await c.query('BEGIN');
      try {
        const out = await fn(c);
        await c.query('COMMIT');
        return out;
      } catch (e) {
        await c.query('ROLLBACK').catch(() => {
          broken = true;
        });
        throw e;
      }
    } finally {
      c.release(broken ? true : undefined);
    }
  }
}
