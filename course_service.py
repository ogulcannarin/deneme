from __future__ import annotations

from course_record import Course
from course_repo import CourseRepo

MAX_COURSES_PER_STUDENT = 3


class CourseService:
    def __init__(self, repo: CourseRepo) -> None:
        self.repo = repo

    def open_course(self, code: str, title: str, seats: int) -> Course:
        course = Course(code, title, seats)
        self.repo.add(course)
        return course

    def enroll(self, code: str, student: str) -> None:
        roster = self.repo.students(code)
        if not isinstance(student, str) or student == '':
            raise ValueError('student name must be a non-empty string')
        if student in roster:
            raise ValueError('student is already enrolled in this course')
        course = self.repo.get(code)
        if len(roster) >= course.seats:
            raise ValueError('course is full')
        if len(self.schedule(student)) >= MAX_COURSES_PER_STUDENT:
            raise ValueError('student already has the maximum number of courses')
        self.repo.set_students(code, roster + [student])

    def drop(self, code: str, student: str) -> None:
        roster = self.repo.students(code)
        if student not in roster:
            raise ValueError('student is not enrolled in this course')
        self.repo.set_students(code, [name for name in roster if name != student])

    def schedule(self, student: str) -> list[str]:
        return [code for code in self.repo.codes() if student in self.repo.students(code)]

    def free_seats(self, code: str) -> int:
        course = self.repo.get(code)
        return course.seats - len(self.repo.students(code))

    def transfer(self, student: str, from_code: str, to_code: str) -> None:
        from_roster = self.repo.students(from_code)
        to_roster = self.repo.students(to_code)
        if from_code == to_code:
            raise ValueError('from_code and to_code must differ')
        if student not in from_roster:
            raise ValueError('student is not enrolled in from_code course')
        if student in to_roster:
            raise ValueError('student is already enrolled in to_code course')
        to_course = self.repo.get(to_code)
        if len(to_roster) >= to_course.seats:
            raise ValueError('to_code course is full')
        new_from = [name for name in from_roster if name != student]
        new_to = to_roster + [student]
        self.repo.set_students(from_code, new_from)
        self.repo.set_students(to_code, new_to)
