import re
from typing import Any

_DAY_PATTERN = re.compile('([0-9]{4})-([0-9]{2})-([0-9]{2})')
_CATEGORY_PATTERN = re.compile('[a-z]+')


def is_valid_day(day: Any) -> bool:
    if not isinstance(day, str):
        return False
    match = _DAY_PATTERN.fullmatch(day)
    if match is None:
        return False
    month = int(match.group(2))
    day_of_month = int(match.group(3))
    return 1 <= month <= 12 and 1 <= day_of_month <= 31


class Expense:
    def __init__(self, id: int, day: str, category: str, cents: int) -> None:
        if type(id) is not int or id < 1:
            raise ValueError('id must be an integer >= 1')
        if not is_valid_day(day):
            raise ValueError('day must be YYYY-MM-DD with month 01-12 and day 01-31')
        if not isinstance(category, str) or _CATEGORY_PATTERN.fullmatch(category) is None:
            raise ValueError('category must be non-empty and contain only a-z letters')
        if type(cents) is not int or cents < 1:
            raise ValueError('cents must be an integer >= 1')
        self.id = id
        self.day = day
        self.category = category
        self.cents = cents

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Expense):
            return NotImplemented
        return (
            self.id == other.id
            and self.day == other.day
            and self.category == other.category
            and self.cents == other.cents
        )

    def __repr__(self) -> str:
        return f'Expense(id={self.id!r}, day={self.day!r}, category={self.category!r}, cents={self.cents!r})'
