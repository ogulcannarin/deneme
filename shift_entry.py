"""Shift entries with strict HH:MM parsing, overnight handling and night-minute accounting."""

MINUTES_PER_DAY = 1440
NIGHT_END_MINUTE = 360
NIGHT_START_MINUTE = 1320
NIGHT_MINUTES_PER_DAY = NIGHT_END_MINUTE + (MINUTES_PER_DAY - NIGHT_START_MINUTE)
_DIGITS = "0123456789"


def parse_hhmm(text: str) -> int:
    """Parse a strict two-digit HH:MM string into minutes since midnight."""
    if not isinstance(text, str) or len(text) != 5 or text[2] != ":":
        raise ValueError(f"invalid time: {text!r}")
    hh = text[0:2]
    mm = text[3:5]
    if any(ch not in _DIGITS for ch in hh + mm):
        raise ValueError(f"invalid time: {text!r}")
    hours = int(hh)
    minutes = int(mm)
    if hours > 23 or minutes > 59:
        raise ValueError(f"time out of range: {text!r}")
    return hours * 60 + minutes


def _night_minutes_before(x: int) -> int:
    """Count night minutes in the absolute interval [0, x)."""
    days, rem = divmod(x, MINUTES_PER_DAY)
    return days * NIGHT_MINUTES_PER_DAY + min(rem, NIGHT_END_MINUTE) + max(0, rem - NIGHT_START_MINUTE)


class Shift:
    """A single work shift belonging to the day it starts on."""

    def __init__(self, worker: str, day: int, start: str, end: str) -> None:
        if not isinstance(worker, str) or not worker.strip():
            raise ValueError("worker must be a non-empty string")
        if isinstance(day, bool) or not isinstance(day, int) or day < 0:
            raise ValueError("day must be a non-negative integer")
        start_min = parse_hhmm(start)
        end_min = parse_hhmm(end)
        if start_min == end_min:
            raise ValueError("start and end must differ")
        self.worker = worker
        self.day = day
        self.start = start
        self.end = end
        self._start_min = start_min
        if end_min > start_min:
            self._minutes = end_min - start_min
        else:
            self._minutes = MINUTES_PER_DAY - start_min + end_min

    def minutes(self) -> int:
        """Return the duration of the shift in minutes."""
        return self._minutes

    def night_minutes(self) -> int:
        """Return the number of shift minutes falling in the 22:00-06:00 window."""
        begin = self._start_min
        finish = begin + self._minutes
        return _night_minutes_before(finish) - _night_minutes_before(begin)

    def span(self) -> tuple[int, int]:
        """Return the absolute half-open interval (start, end) in minutes."""
        base = self.day * MINUTES_PER_DAY
        absolute_start = base + self._start_min
        return absolute_start, absolute_start + self._minutes
