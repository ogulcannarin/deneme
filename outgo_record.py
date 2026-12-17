import re

_DAY_RE = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')
_CATEGORY_RE = re.compile(r'[a-z]+')


def _check_positive_int(value: object, name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f'{name} must be an integer')
    if value < 1:
        raise ValueError(f'{name} must be >= 1')


def _check_day(value: object) -> None:
    if not isinstance(value, str) or _DAY_RE.fullmatch(value) is None:
        raise ValueError('day must be in YYYY-MM-DD format')
    month = int(value[5:7])
    day = int(value[8:10])
    if not 1 <= month <= 12:
        raise ValueError('day month must be 01-12')
    if not 1 <= day <= 31:
        raise ValueError('day must be 01-31')


def _check_category(value: object) -> None:
    if not isinstance(value, str) or _CATEGORY_RE.fullmatch(value) is None:
        raise ValueError('category must be non-empty and contain only a-z')


class Expense:
    """Validated expense record. Fields are read-only after construction."""

    def __init__(self, id: int, day: str, category: str, cents: int) -> None:
        _check_positive_int(id, 'id')
        _check_day(day)
        _check_category(category)
        _check_positive_int(cents, 'cents')
        self._id = id
        self._day = day
        self._category = category
        self._cents = cents

    @property
    def id(self) -> int:
        return self._id

    @property
    def day(self) -> str:
        return self._day

    @property
    def category(self) -> str:
        return self._category

    @property
    def cents(self) -> int:
        return self._cents

    def _key(self) -> tuple[int, str, str, int]:
        return (self._id, self._day, self._category, self._cents)

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Expense):
            return NotImplemented
        return self._key() == other._key()

    def __hash__(self) -> int:
        return hash(self._key())
