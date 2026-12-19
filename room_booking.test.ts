import { describe, it, expect } from 'vitest';
import { RoomBooking, BookingError } from './room_booking';
import type { BookingProblem } from './room_booking';
import { DATABASE_URL } from './sandbox_services';

let counter = 0;

async function withOffice(fn: (rb: RoomBooking, office: string) => Promise<void>): Promise<void> {
  counter += 1;
  const office = 'office_' + String(counter);
  const rb = new RoomBooking(DATABASE_URL, office);
  await rb.init();
  try {
    await fn(rb, office);
  } finally {
    await rb.close();
  }
}

async function problemOf(p: Promise<unknown>): Promise<string> {
  try {
    await p;
    return 'ok';
  } catch (e) {
    if (e instanceof BookingError) return e.code;
    throw e;
  }
}

function codeFrom(e: unknown): string {
  return e instanceof BookingError ? e.code : 'other';
}

async function setupRooms(rb: RoomBooking): Promise<void> {
  await rb.setRoom('A', 4);
  await rb.setRoom('B', 4);
  await rb.setRoom('C', 2);
  await rb.setRoom('D', 10);
  await rb.book('C', 0, 10, 1, 'x');
}

describe('schema and rooms', () => {
  it('init creates the tables and can be repeated without losing existing bookings', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 2, 'Ann');
    await rb.init();
    const list = await rb.agenda('A', 0, 100);
    expect(list.map((b) => b.id)).toEqual([id]);
  }));

  it('setRoom adds a room that can then take a booking', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 1, 'Ann');
    expect(typeof id).toBe('number');
  }));

  it('setRoom changes the seats of an existing room', () => withOffice(async (rb) => {
    await rb.setRoom('A', 2);
    await rb.setRoom('A', 5);
    expect(await problemOf(rb.book('A', 0, 10, 5, 'Ann'))).toBe('ok');
    expect(await problemOf(rb.book('A', 20, 30, 6, 'Bo'))).toBe('too_many_people');
  }));

  it('setRoom accepts exactly 1 seat', () => withOffice(async (rb) => {
    expect(await problemOf(rb.setRoom('A', 1))).toBe('ok');
    expect(await problemOf(rb.book('A', 0, 10, 1, 'Ann'))).toBe('ok');
    expect(await problemOf(rb.book('A', 20, 30, 2, 'Bo'))).toBe('too_many_people');
  }));

  it('setRoom rejects 0 seats with code invalid', () => withOffice(async (rb) => {
    expect(await problemOf(rb.setRoom('A', 0))).toBe('invalid');
  }));

  it('setRoom rejects -1 seats with code invalid', () => withOffice(async (rb) => {
    expect(await problemOf(rb.setRoom('A', -1))).toBe('invalid');
  }));

  it('setRoom rejects 1.5 seats with code invalid', () => withOffice(async (rb) => {
    expect(await problemOf(rb.setRoom('A', 1.5))).toBe('invalid');
  }));

  it('setRoom keeps existing bookings unchanged when the seats change', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 3, 'Ann');
    await rb.setRoom('A', 2);
    const list = await rb.agenda('A', 0, 100);
    expect(list).toEqual([expect.objectContaining({ id, start: 0, end: 10, people: 3, who: 'Ann' })]);
  }));
});

describe('book', () => {
  it('book returns a numeric id, different for each new booking', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id1 = await rb.book('A', 0, 10, 1, 'a');
    const id2 = await rb.book('A', 10, 20, 1, 'b');
    expect(typeof id1).toBe('number');
    expect(typeof id2).toBe('number');
    expect(id1).not.toBe(id2);
  }));

  it('book rejects end equal to start with code invalid', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    expect(await problemOf(rb.book('A', 5, 5, 1, 'x'))).toBe('invalid');
  }));

  it('book rejects end before start with code invalid', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    expect(await problemOf(rb.book('A', 10, 5, 1, 'x'))).toBe('invalid');
  }));

  it('book rejects people 0 with code invalid', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    expect(await problemOf(rb.book('A', 0, 10, 0, 'x'))).toBe('invalid');
  }));

  it('book checks invalid before unknown_room', () => withOffice(async (rb) => {
    expect(await problemOf(rb.book('zz', 10, 5, 1, 'x'))).toBe('invalid');
  }));

  it('book with an unknown room gives code unknown_room', () => withOffice(async (rb) => {
    expect(await problemOf(rb.book('zz', 0, 10, 1, 'x'))).toBe('unknown_room');
  }));

  it('book accepts exactly the seats count of people', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    expect(await problemOf(rb.book('A', 0, 10, 4, 'x'))).toBe('ok');
  }));

  it('book with one person more than the seats gives too_many_people', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    expect(await problemOf(rb.book('A', 0, 10, 5, 'x'))).toBe('too_many_people');
  }));

  it('book checks too_many_people before overlap', () => withOffice(async (rb) => {
    await rb.setRoom('A', 2);
    await rb.book('A', 0, 10, 2, 'x');
    expect(await problemOf(rb.book('A', 5, 15, 3, 'y'))).toBe('too_many_people');
  }));

  it('book gives overlap when the new period starts inside an existing booking', () => withOffice(async (rb) => {
    await rb.setRoom('A', 10);
    await rb.book('A', 10, 20, 2, 'x');
    expect(await problemOf(rb.book('A', 15, 25, 2, 'y'))).toBe('overlap');
  }));

  it('book gives overlap when the new period ends inside an existing booking', () => withOffice(async (rb) => {
    await rb.setRoom('A', 10);
    await rb.book('A', 10, 20, 2, 'x');
    expect(await problemOf(rb.book('A', 5, 15, 2, 'y'))).toBe('overlap');
  }));

  it('book gives overlap when the new period contains an existing booking', () => withOffice(async (rb) => {
    await rb.setRoom('A', 10);
    await rb.book('A', 10, 20, 2, 'x');
    expect(await problemOf(rb.book('A', 0, 30, 2, 'y'))).toBe('overlap');
  }));

  it('book gives overlap for the identical period', () => withOffice(async (rb) => {
    await rb.setRoom('A', 10);
    await rb.book('A', 10, 20, 2, 'x');
    expect(await problemOf(rb.book('A', 10, 20, 2, 'y'))).toBe('overlap');
  }));

  it('book gives overlap when the new period lies inside an existing booking', () => withOffice(async (rb) => {
    await rb.setRoom('A', 10);
    await rb.book('A', 10, 20, 2, 'x');
    expect(await problemOf(rb.book('A', 12, 13, 2, 'y'))).toBe('overlap');
  }));

  it('a booking may begin exactly when another ends and end exactly when another begins', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    expect(await problemOf(rb.book('A', 0, 10, 1, 'x'))).toBe('ok');
    expect(await problemOf(rb.book('A', 10, 20, 1, 'y'))).toBe('ok');
    expect(await problemOf(rb.book('A', -10, 0, 1, 'z'))).toBe('ok');
  }));

  it('negative whole-minute times are booked like any others', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    expect(await problemOf(rb.book('A', -30, -10, 1, 'x'))).toBe('ok');
    expect(await problemOf(rb.book('A', -20, -15, 1, 'y'))).toBe('overlap');
  }));

  it('bookings in different rooms of the same office may use the same period', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    await rb.setRoom('B', 4);
    expect(await problemOf(rb.book('A', 0, 10, 1, 'x'))).toBe('ok');
    expect(await problemOf(rb.book('B', 0, 10, 1, 'y'))).toBe('ok');
  }));

  it('invalid is checked before too_many_people', () => withOffice(async (rb) => {
    await rb.setRoom('A', 2);
    expect(await problemOf(rb.book('A', 10, 10, 99, 'x'))).toBe('invalid');
  }));
});

describe('reschedule', () => {
  it('reschedule moves a booking to the new period', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 1, 'x');
    expect(await rb.reschedule(id, 30, 40)).toBe(true);
    const list = await rb.agenda('A', 0, 100);
    expect(list).toEqual([expect.objectContaining({ id, start: 30, end: 40 })]);
  }));

  it('reschedule may overlap the booking own old period', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 1, 'x');
    expect(await rb.reschedule(id, 5, 15)).toBe(true);
  }));

  it('reschedule of an unknown id returns false', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 1, 'x');
    expect(await rb.cancel(id)).toBe(true);
    expect(await rb.reschedule(id, 0, 5)).toBe(false);
  }));

  it('reschedule into another booking gives code overlap and leaves the booking unchanged', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    await rb.book('A', 0, 10, 1, 'x');
    const y = await rb.book('A', 20, 30, 1, 'y');
    expect(await problemOf(rb.reschedule(y, 5, 15))).toBe('overlap');
    const list = await rb.agenda('A', 0, 100);
    expect(list.map((b) => b.start)).toEqual([0, 20]);
  }));

  it('reschedule with end not after start gives code invalid and leaves the booking unchanged', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 1, 'x');
    expect(await problemOf(rb.reschedule(id, 5, 5))).toBe('invalid');
    const list = await rb.agenda('A', 0, 100);
    expect(list).toEqual([expect.objectContaining({ id, start: 0, end: 10 })]);
  }));

  it('reschedule may move a booking to begin exactly when another ends', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    await rb.book('A', 0, 10, 1, 'x');
    const y = await rb.book('A', 20, 30, 1, 'y');
    expect(await rb.reschedule(y, 10, 15)).toBe(true);
  }));
});

describe('cancel', () => {
  it('cancel returns true for an existing booking, false afterwards, and frees its period', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 1, 'x');
    expect(await rb.cancel(id)).toBe(true);
    expect(await rb.cancel(id)).toBe(false);
    expect(await problemOf(rb.book('A', 0, 10, 1, 'y'))).toBe('ok');
  }));
});

describe('freeRooms', () => {
  it('freeRooms lists rooms with enough seats and no booking, fewest seats first then by name', () => withOffice(async (rb) => {
    await setupRooms(rb);
    expect(await rb.freeRooms(0, 10, 2)).toEqual(['A', 'B', 'D']);
  }));

  it('freeRooms counts a room with exactly enough seats as having enough', () => withOffice(async (rb) => {
    await setupRooms(rb);
    expect(await rb.freeRooms(0, 10, 4)).toEqual(['A', 'B', 'D']);
    expect(await rb.freeRooms(0, 10, 5)).toEqual(['D']);
  }));

  it('freeRooms ignores a booking that ends exactly when the period starts or starts exactly when it ends', () => withOffice(async (rb) => {
    await setupRooms(rb);
    expect(await rb.freeRooms(10, 20, 2)).toEqual(['C', 'A', 'B', 'D']);
    expect(await rb.freeRooms(-10, 0, 2)).toEqual(['C', 'A', 'B', 'D']);
  }));

  it('freeRooms excludes a room whose booking partly overlaps the period', () => withOffice(async (rb) => {
    await setupRooms(rb);
    expect(await rb.freeRooms(9, 20, 2)).toEqual(['A', 'B', 'D']);
  }));

  it('freeRooms lists only rooms of its own office', () => withOffice(async (rb, office) => {
    await setupRooms(rb);
    const other = new RoomBooking(DATABASE_URL, 'other_' + office);
    await other.init();
    try {
      await other.setRoom('E', 1);
      expect(await rb.freeRooms(0, 10, 1)).toEqual(['A', 'B', 'D']);
      expect(await other.freeRooms(0, 10, 1)).toEqual(['E']);
    } finally {
      await other.close();
    }
  }));
});

describe('agenda', () => {
  it('agenda returns the overlapping bookings of the room ordered by start', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    await rb.book('A', 20, 30, 1, 'p');
    await rb.book('A', 0, 10, 1, 'q');
    await rb.book('A', 40, 50, 1, 'r');
    const list = await rb.agenda('A', 5, 25);
    expect(list.map((b) => b.start)).toEqual([0, 20]);
  }));

  it('agenda excludes bookings that only touch the period', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    await rb.book('A', 0, 10, 1, 'p');
    await rb.book('A', 20, 30, 1, 'q');
    expect(await rb.agenda('A', 10, 20)).toEqual([]);
  }));

  it('agenda entries hold id, room, start, end, people and who of the booking', () => withOffice(async (rb) => {
    await rb.setRoom('A', 4);
    const id = await rb.book('A', 0, 10, 2, 'Ann');
    expect(await rb.agenda('A', 0, 10)).toEqual([{ id, room: 'A', start: 0, end: 10, people: 2, who: 'Ann' }]);
  }));

  it('agenda of an unknown room gives code unknown_room', () => withOffice(async (rb) => {
    expect(await problemOf(rb.agenda('nope', 0, 10))).toBe('unknown_room');
  }));
});

describe('offices and instances', () => {
  it('rooms and bookings of one office are invisible to another office', () => withOffice(async (rb, office) => {
    const other = new RoomBooking(DATABASE_URL, 'other_' + office);
    await other.init();
    try {
      await rb.setRoom('A', 1);
      await rb.setRoom('B', 1);
      await other.setRoom('A', 1);
      expect(await problemOf(rb.book('A', 0, 10, 1, 'x'))).toBe('ok');
      expect(await problemOf(other.book('A', 0, 10, 1, 'y'))).toBe('ok');
      expect((await rb.agenda('A', 0, 100)).length).toBe(1);
      expect((await other.agenda('A', 0, 100)).length).toBe(1);
      expect(await problemOf(other.book('B', 0, 10, 1, 'z'))).toBe('unknown_room');
    } finally {
      await other.close();
    }
  }));

  it('a second instance of the same office sees a booking made through the first', () => withOffice(async (rb, office) => {
    await rb.setRoom('A', 4);
    await rb.book('A', 0, 10, 1, 'x');
    const second = new RoomBooking(DATABASE_URL, office);
    try {
      expect(await problemOf(second.book('A', 5, 15, 1, 'y'))).toBe('overlap');
      expect((await second.agenda('A', 0, 100)).length).toBe(1);
    } finally {
      await second.close();
    }
  }));

  it('when 8 instances book the same slot at once exactly one succeeds and the others get overlap', () => withOffice(async (rb, office) => {
    await rb.setRoom('A', 4);
    const servers = Array.from({ length: 8 }, () => new RoomBooking(DATABASE_URL, office));
    try {
      const results = await Promise.allSettled(servers.map((s) => s.book('A', 0, 10, 1, 'x')));
      const fulfilled = results.filter((r) => r.status === 'fulfilled');
      expect(fulfilled.length).toBe(1);
      const codes: string[] = [];
      for (const r of results) {
        if (r.status === 'rejected') codes.push(codeFrom(r.reason));
      }
      expect(codes.length).toBe(7);
      expect(codes.every((c) => c === 'overlap')).toBe(true);
    } finally {
      await Promise.all(servers.map((s) => s.close()));
    }
  }));

  it('BookingError is an Error carrying the code of the problem', () => withOffice(async (rb) => {
    const err = (await rb.book('A', 5, 5, 1, 'x').catch((e: unknown) => e)) as BookingError;
    expect(err).toBeInstanceOf(BookingError);
    expect(err).toBeInstanceOf(Error);
    expect(err.code).toBe('invalid');
  }));

  it('close resolves once the instance is closed', async () => {
    const rb = new RoomBooking(DATABASE_URL, 'close_check_office');
    await rb.init();
    await expect(rb.close()).resolves.toBeUndefined();
  });

  it('BookingProblem covers exactly the four codes the product returns', () => withOffice(async (rb) => {
    await rb.setRoom('A', 1);
    await rb.book('A', 0, 10, 1, 'x');
    const codes = [
      await problemOf(rb.book('A', 5, 5, 1, 'x')),
      await problemOf(rb.book('zz', 0, 10, 1, 'x')),
      await problemOf(rb.book('A', 20, 30, 2, 'x')),
      await problemOf(rb.book('A', 5, 6, 1, 'x')),
    ];
    const known: BookingProblem[] = ['unknown_room', 'too_many_people', 'overlap', 'invalid'];
    for (const c of codes) {
      expect(known).toContain(c);
    }
    expect([...codes].sort()).toEqual(['invalid', 'overlap', 'too_many_people', 'unknown_room']);
  }));
});
