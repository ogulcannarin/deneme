import { Lesson } from "./lesson_record";

export class NotFoundError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "NotFoundError";
  }
}

interface Entry {
  lesson: Lesson;
  students: string[];
}

function isPlainObject(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function sameKeys(obj: Record<string, unknown>, expected: string[]): boolean {
  const keys = Object.keys(obj).slice().sort();
  const want = expected.slice().sort();
  if (keys.length !== want.length) return false;
  for (let i = 0; i < keys.length; i++) {
    if (keys[i] !== want[i]) return false;
  }
  return true;
}

export class LessonRepo {
  private readonly entries = new Map<string, Entry>();

  add(lesson: Lesson): void {
    if (this.entries.has(lesson.code)) {
      throw new RangeError("duplicate lesson code");
    }
    this.entries.set(lesson.code, { lesson, students: [] });
  }

  get(code: string): Lesson {
    return this.entry(code).lesson;
  }

  codes(): string[] {
    return Array.from(this.entries.keys()).sort();
  }

  students(code: string): string[] {
    return this.entry(code).students.slice().sort();
  }

  setStudents(code: string, students: string[]): void {
    this.entry(code).students = students.slice();
  }

  snapshot(): string {
    const lessons = this.codes().map((code) => {
      const e = this.entry(code);
      return {
        code: e.lesson.code,
        seats: e.lesson.seats,
        students: e.students.slice().sort(),
        title: e.lesson.title,
      };
    });
    return JSON.stringify({ lessons });
  }

  static restore(text: string): LessonRepo {
    let data: unknown;
    try {
      data = JSON.parse(text);
    } catch {
      throw new RangeError("snapshot is not valid JSON");
    }
    if (!isPlainObject(data) || !sameKeys(data, ["lessons"]) || !Array.isArray(data.lessons)) {
      throw new RangeError("invalid snapshot structure");
    }
    const repo = new LessonRepo();
    for (const item of data.lessons as unknown[]) {
      if (!isPlainObject(item) || !sameKeys(item, ["code", "seats", "students", "title"])) {
        throw new RangeError("invalid lesson structure");
      }
      if (!Array.isArray(item.students) || !item.students.every((s) => typeof s === "string")) {
        throw new RangeError("invalid student list");
      }
      if (typeof item.code !== "string" || typeof item.title !== "string" || typeof item.seats !== "number") {
        throw new RangeError("invalid lesson fields");
      }
      const lesson = new Lesson(item.code, item.title, item.seats);
      if (repo.entries.has(lesson.code)) {
        throw new RangeError("duplicate lesson code");
      }
      repo.entries.set(lesson.code, { lesson, students: (item.students as string[]).slice() });
    }
    return repo;
  }

  private entry(code: string): Entry {
    const e = this.entries.get(code);
    if (e === undefined) {
      throw new NotFoundError("lesson not found");
    }
    return e;
  }
}
