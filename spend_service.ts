import { Spend } from "./spend_record";
import { SpendRepo } from "./spend_repo";

const MONTH_RE = /^\d{4}-(0[1-9]|1[0-2])$/;

function checkMonth(month: string): void {
  if (typeof month !== "string" || !MONTH_RE.test(month)) {
    throw new RangeError("month must have the form YYYY-MM with MM 01-12");
  }
}

export class SpendService {
  repo: SpendRepo;

  constructor(repo: SpendRepo) {
    this.repo = repo;
  }

  record(day: string, category: string, cents: number, note: string = ""): Spend {
    let maxId = 0;
    for (const existing of this.repo.all()) {
      if (existing.id > maxId) {
        maxId = existing.id;
      }
    }
    const s = new Spend(maxId + 1, day, category, cents, note);
    this.repo.add(s);
    return s;
  }

  monthTotal(month: string): number {
    checkMonth(month);
    let total = 0;
    for (const s of this.repo.all()) {
      if (s.day.slice(0, 7) === month) {
        total += s.cents;
      }
    }
    return total;
  }

  byCategory(month: string): Record<string, number> {
    checkMonth(month);
    const totals = new Map<string, number>();
    for (const s of this.repo.all()) {
      if (s.day.slice(0, 7) === month) {
        totals.set(s.category, (totals.get(s.category) ?? 0) + s.cents);
      }
    }
    return Object.fromEntries(totals);
  }

  largest(n: number): Spend[] {
    if (!Number.isInteger(n) || n < 0) {
      throw new RangeError("n must be an integer >= 0");
    }
    return this.repo
      .all()
      .sort((a, b) => (b.cents - a.cents) || (a.id - b.id))
      .slice(0, n);
  }
}
