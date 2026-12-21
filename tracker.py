from typing import Any


def _is_valid_time(value: Any) -> bool:
    if not isinstance(value, str) or len(value) != 5 or value[2] != ':':
        return False
    hours = value[:2]
    minutes = value[3:]
    if not all(ch in '0123456789' for ch in hours + minutes):
        return False
    return int(hours) <= 23 and int(minutes) <= 59


def _check_name(name: Any) -> str:
    if not isinstance(name, str) or not name.strip():
        raise ValueError('medicine name must be a non-empty text')
    return name.strip()


def _check_times(times: Any) -> list[str]:
    if not isinstance(times, (list, tuple)):
        raise ValueError('times must be a list of HH:MM texts')
    if not times:
        raise ValueError('at least one dose time is required')
    result: list[str] = []
    for value in times:
        if not _is_valid_time(value):
            raise ValueError(f'invalid time {value!r}, expected HH:MM in 24-hour format')
        result.append(value)
    return result


def _check_count(count: Any) -> int:
    if isinstance(count, bool) or not isinstance(count, int):
        raise ValueError('count must be a whole number')
    if count < 0:
        raise ValueError('count must not be negative')
    return count


class Tracker:
    """In-memory store of medicines, their dose times (HH:MM) and remaining counts."""

    def __init__(self) -> None:
        self._times: dict[str, list[str]] = {}
        self._counts: dict[str, int] = {}

    def _key(self, name: Any) -> str:
        key = name.strip() if isinstance(name, str) else name
        if key not in self._times:
            raise KeyError(f'unknown medicine: {name}')
        return key

    def add(self, name: str, times: list[str], count: int) -> None:
        key = _check_name(name)
        schedule = _check_times(times)
        amount = _check_count(count)
        self._times[key] = schedule
        self._counts[key] = amount

    def names(self) -> list[str]:
        return list(self._times)

    def times(self, name: str) -> list[str]:
        return list(self._times[self._key(name)])

    def remaining(self, name: str) -> int:
        return self._counts[self._key(name)]

    def set_remaining(self, name: str, count: int) -> None:
        key = self._key(name)
        self._counts[key] = _check_count(count)
