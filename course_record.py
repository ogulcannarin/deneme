from __future__ import annotations


class Course:
    def __init__(self, code: str, title: str, seats: int) -> None:
        if not _valid_code(code):
            raise ValueError('code must be three uppercase letters followed by three digits')
        if not isinstance(title, str) or title == '':
            raise ValueError('title must be a non-empty string')
        if isinstance(seats, bool) or not isinstance(seats, int) or seats < 1:
            raise ValueError('seats must be an integer of at least 1')
        self.code = code
        self.title = title
        self.seats = seats

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Course):
            return NotImplemented
        return (self.code, self.title, self.seats) == (other.code, other.title, other.seats)

    def __repr__(self) -> str:
        return 'Course(code={!r}, title={!r}, seats={!r})'.format(self.code, self.title, self.seats)


def _valid_code(code: object) -> bool:
    if not isinstance(code, str) or len(code) != 6:
        return False
    letters = code[:3]
    digits = code[3:]
    return all(ch.isupper() and ch.isalpha() for ch in letters) and all(ch.isdecimal() for ch in digits)
