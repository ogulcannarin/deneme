export class Lesson {
  readonly code: string;
  readonly title: string;
  readonly seats: number;

  constructor(code: string, title: string, seats: number) {
    if (typeof code !== "string" || !/^[A-Z]{3}[0-9]{3}$/.test(code)) {
      throw new RangeError("invalid lesson code");
    }
    if (typeof title !== "string" || title === "") {
      throw new RangeError("invalid lesson title");
    }
    if (typeof seats !== "number" || !Number.isInteger(seats) || seats < 1) {
      throw new RangeError("invalid seat count");
    }
    this.code = code;
    this.title = title;
    this.seats = seats;
  }
}
