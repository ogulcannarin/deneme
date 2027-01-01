const DAY_RE = /^\d{4}-(0[1-9]|1[0-2])-(0[1-9]|[12]\d|3[01])$/;
const CAT_RE = /^[a-z]+$/;

export class Spend {
  readonly id: number;
  readonly day: string;
  readonly category: string;
  readonly cents: number;
  readonly note: string;

  constructor(id: number, day: string, category: string, cents: number, note: string = "") {
    if (!Number.isInteger(id) || id < 1) {
      throw new RangeError("id must be an integer >= 1");
    }
    if (typeof day !== "string" || !DAY_RE.test(day)) {
      throw new RangeError("day must have the form YYYY-MM-DD");
    }
    if (typeof category !== "string" || !CAT_RE.test(category)) {
      throw new RangeError("category must be non-empty lowercase a-z");
    }
    if (!Number.isInteger(cents) || cents < 1) {
      throw new RangeError("cents must be an integer >= 1");
    }
    if (typeof note !== "string" || note.includes(",") || note.includes("\n") || note.includes("\r")) {
      throw new RangeError("note must not contain a comma or a line break");
    }
    this.id = id;
    this.day = day;
    this.category = category;
    this.cents = cents;
    this.note = note;
  }
}
