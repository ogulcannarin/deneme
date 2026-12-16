import { Spend } from "./spend_record";

export class NotFoundError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "NotFoundError";
  }
}

const HEADER = "id,day,category,cents,note";
const INT_RE = /^-?\d+$/;

function compareByDayThenId(a: Spend, b: Spend): number {
  if (a.day !== b.day) {
    return a.day < b.day ? -1 : 1;
  }
  return a.id - b.id;
}

export class SpendRepo {
  private readonly items: Map<number, Spend> = new Map<number, Spend>();

  add(s: Spend): void {
    if (this.items.has(s.id)) {
      throw new RangeError(`duplicate id ${s.id}`);
    }
    this.items.set(s.id, s);
  }

  remove(id: number): void {
    if (!this.items.has(id)) {
      throw new NotFoundError(`no spend with id ${id}`);
    }
    this.items.delete(id);
  }

  all(): Spend[] {
    return [...this.items.values()].sort(compareByDayThenId);
  }

  private byId(): Spend[] {
    return [...this.items.values()].sort((a, b) => a.id - b.id);
  }

  toCsv(): string {
    const lines: string[] = [HEADER];
    for (const s of this.byId()) {
      lines.push(`${s.id},${s.day},${s.category},${s.cents},${s.note}`);
    }
    return lines.join("\n");
  }

  static fromCsv(text: string): SpendRepo {
    const lines = text.split("\n");
    if (lines.length > 0 && lines[lines.length - 1] === "") {
      lines.pop();
    }
    if (lines.length === 0 || lines[0] !== HEADER) {
      throw new RangeError("CSV header must be exactly id,day,category,cents,note");
    }
    const repo = new SpendRepo();
    for (let i = 1; i < lines.length; i++) {
      const fields = lines[i].split(",");
      if (fields.length !== 5) {
        throw new RangeError(`row ${i + 1} must have exactly 5 fields`);
      }
      const idText = fields[0];
      const day = fields[1];
      const category = fields[2];
      const centsText = fields[3];
      const note = fields[4];
      if (!INT_RE.test(idText) || !INT_RE.test(centsText)) {
        throw new RangeError(`row ${i + 1} has a non-integer id or cents`);
      }
      const s = new Spend(Number(idText), day, category, Number(centsText), note);
      repo.add(s);
    }
    return repo;
  }
}
