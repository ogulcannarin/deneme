import { Lesson, assertSeatCount } from "./lesson_record";
import { LessonRepo } from "./lesson_repo";

const MAX_LESSONS_PER_STUDENT = 3;

export class LessonService {
  repo: LessonRepo;

  constructor(repo: LessonRepo) {
    this.repo = repo;
  }

  openLesson(code: string, title: string, seats: number): Lesson {
    const lesson = new Lesson(code, title, seats);
    this.repo.add(lesson);
    return lesson;
  }

  enroll(code: string, student: string): void {
    const lesson = this.repo.get(code);
    if (typeof student !== "string" || student === "") {
      throw new RangeError("invalid student name");
    }
    const current = this.repo.students(code);
    if (current.includes(student)) {
      throw new RangeError("student already enrolled");
    }
    if (current.length >= lesson.seats) {
      throw new RangeError("lesson is full");
    }
    if (this.schedule(student).length >= MAX_LESSONS_PER_STUDENT) {
      throw new RangeError("student has too many lessons");
    }
    this.repo.setStudents(code, [...current, student]);
  }

  drop(code: string, student: string): void {
    this.repo.get(code);
    const current = this.repo.students(code);
    if (!current.includes(student)) {
      throw new RangeError("student not enrolled");
    }
    this.repo.setStudents(
      code,
      current.filter((s) => s !== student),
    );
  }

  schedule(student: string): string[] {
    return this.repo.codes().filter((code) => this.repo.students(code).includes(student));
  }

  freeSeats(code: string): number {
    const lesson = this.repo.get(code);
    return Math.max(0, lesson.seats - this.repo.students(code).length);
  }

  setSeats(code: string, seats: number): void {
    const lesson = this.repo.get(code);
    assertSeatCount(seats);
    const enrolled = this.repo.students(code).length;
    if (seats < enrolled) {
      throw new RangeError("seats below enrolled student count");
    }
    lesson.seats = seats;
  }

  transfer(student: string, fromCode: string, toCode: string): void {
    const fromLesson = this.repo.get(fromCode);
    const toLesson = this.repo.get(toCode);
    const fromStudents = this.repo.students(fromCode);
    if (!fromStudents.includes(student)) {
      throw new RangeError("student not enrolled");
    }
    const toStudents = this.repo.students(toCode);
    if (toStudents.includes(student)) {
      throw new RangeError("student already enrolled");
    }
    if (toStudents.length >= toLesson.seats) {
      throw new RangeError("lesson is full");
    }
    void fromLesson;
    const newFrom = fromStudents.filter((s) => s !== student);
    const newTo = [...toStudents, student];
    this.repo.setStudents(fromCode, newFrom);
    this.repo.setStudents(toCode, newTo);
  }
}
