import re
from typing import Any

_DAY_PATTERN = re.compile(r'[0-9]{4}-(?:0[1-9]|1[0-2])-(?:0[1-9]|[12][0-9]|3[01])')
_CATEGORY_PATTERN = re.compile(r'[a-z]+')


def _is_plain_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class Expense:
    __slots__ = ('id', 'day', 'category', 'cents')

    def __init__(self, id: int, day: str, category: str, cents: int) -> None:
        if not _is_plain_int(id) or id < 1:
            raise ValueError('id must be an integer >= 1')
        if not isinstance(day, str) or _DAY_PATTERN.fullmatch(day) is None:
            raise ValueError('day must have the form YYYY-MM-DD with month 01-12 and day 01-31')
        if not isinstance(category, str) or _CATEGORY_PATTERN.fullmatch(category) is None:
            raise ValueError('category must be a non-empty string of lowercase a-z letters')
        if not _is_plain_int(cents) or cents < 1:
            raise ValueError('cents must be an integer >= 1')
        self.id = id
        self.day = day
        self.category = category
        self.cents = cents

    def _key(self) -> tuple[int, str, str, int]:
        return (self.id, self.day, self.category, self.cents)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Expense):
            return NotImplemented
        return self._key() == other._key()

    def __hash__(self) -> int:
        return hash(self._key())

    def __repr__(self) -> str:
        return 'Expense(id={!r}, day={!r}, category={!r}, cents={!r})'.format(
            self.id, self.day, self.category, self.cents
        )
