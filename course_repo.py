from __future__ import annotations

import json
from typing import Any

from course_record import Course


class CourseRepo:
    def __init__(self) -> None:
        self._courses: dict[str, Course] = {}
        self._students: dict[str, list[str]] = {}

    def add(self, course: Course) -> None:
        if not isinstance(course, Course):
            raise ValueError('course must be a Course instance')
        if course.code in self._courses:
            raise ValueError('course code already exists')
        self._courses[course.code] = Course(course.code, course.title, course.seats)
        self._students[course.code] = []

    def get(self, code: str) -> Course:
        if code not in self._courses:
            raise KeyError(code)
        stored = self._courses[code]
        return Course(stored.code, stored.title, stored.seats)

    def codes(self) -> list[str]:
        return sorted(self._courses)

    def students(self, code: str) -> list[str]:
        if code not in self._students:
            raise KeyError(code)
        return sorted(self._students[code])

    def set_students(self, code: str, students: list[str]) -> None:
        if code not in self._students:
            raise KeyError(code)
        self._students[code] = list(students)

    def snapshot(self) -> str:
        courses: list[dict[str, Any]] = []
        for code in self.codes():
            course = self._courses[code]
            courses.append({
                'code': course.code,
                'title': course.title,
                'seats': course.seats,
                'students': self.students(code),
            })
        return json.dumps({'courses': courses}, sort_keys=True)

    @classmethod
    def restore(cls, text: str) -> CourseRepo:
        if not isinstance(text, str):
            raise ValueError('snapshot text must be a string')
        try:
            data = json.loads(text)
        except ValueError as exc:
            raise ValueError('snapshot is not valid JSON') from exc
        if not isinstance(data, dict) or set(data.keys()) != {'courses'}:
            raise ValueError('snapshot must be an object with exactly the key courses')
        items = data['courses']
        if not isinstance(items, list):
            raise ValueError('courses must be a list')
        repo = cls()
        for item in items:
            if not isinstance(item, dict) or set(item.keys()) != {'code', 'title', 'seats', 'students'}:
                raise ValueError('course item must have exactly the keys code, title, seats, students')
            seats = item['seats']
            students = item['students']
            if isinstance(seats, bool) or not isinstance(seats, int):
                raise ValueError('seats must be an integer')
            if not isinstance(students, list):
                raise ValueError('students must be a list')
            if not all(isinstance(name, str) for name in students):
                raise ValueError('every student must be a string')
            course = Course(item['code'], item['title'], seats)
            repo.add(course)
            repo.set_students(course.code, students)
        return repo
