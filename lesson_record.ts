export function assertSeatCount(seats: unknown): asserts seats is number {
  if (typeof seats !== "number" || !Number.isInteger(seats) || seats < 1) {
    throw new RangeError("invalid seat count");
  }
}

export class Lesson {
  readonly code: string;
  readonly title: string;
  seats: number;

  constructor(code: string, title: string, seats: number) {
    if (typeof code !== "string" || !/^[A-Z]{3}[0-9]{3}$/.test(code)) {
      throw new RangeError("invalid lesson code");
    }
    if (typeof title !== "string" || title === "") {
      throw new RangeError("invalid lesson title");
    }
    assertSeatCount(seats);
    this.code = code;
    this.title = title;
    this.seats = seats;
  }
}
