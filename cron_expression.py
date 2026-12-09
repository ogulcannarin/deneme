"""Standard-library cron expression parser and next-run calculator.

Supported syntax per field: '*', single numbers, comma lists, ranges a-b,
and steps */n and a-b/n. Fields are minute, hour, day-of-month, month and
day-of-week (0 = Sunday, valid range 0-6). All datetimes are naive.
"""

from datetime import date, datetime, time, timedelta
from typing import FrozenSet, List, Tuple

_FIELD_SPECS: Tuple[Tuple[str, int, int], ...] = (
    ('minute', 0, 59),
    ('hour', 0, 23),
    ('day of month', 1, 31),
    ('month', 1, 12),
    ('day of week', 0, 6),
)

_SEARCH_HORIZON_DAYS = 8 * 366
_DIGITS: FrozenSet[str] = frozenset('0123456789')


def _parse_int(text: str, field: str, expression: str) -> int:
    """Parse a non-empty run of ASCII digits into an int.

    Raises ValueError for anything else (signs, spaces, letters, empty text).
    """
    if not text or not all(ch in _DIGITS for ch in text):
        raise ValueError('invalid number %r in %s field of %r' % (text, field, expression))
    return int(text)


def _parse_field(text: str, low: int, high: int, field: str, expression: str) -> Tuple[int, ...]:
    """Parse one cron field into a sorted tuple of allowed values."""
    values = set()
    for item in text.split(','):
        if item == '':
            raise ValueError('empty list item in %s field of %r' % (field, expression))
        base = item
        step = 1
        has_step = False
        if '/' in item:
            parts = item.split('/')
            if len(parts) != 2:
                raise ValueError('malformed step in %s field of %r' % (field, expression))
            base, step_text = parts
            step = _parse_int(step_text, field, expression)
            if step == 0:
                raise ValueError('step must be greater than 0 in %s field of %r' % (field, expression))
            has_step = True
        if base == '':
            raise ValueError('missing value in %s field of %r' % (field, expression))
        if base == '*':
            start, end = low, high
        elif '-' in base:
            parts = base.split('-')
            if len(parts) != 2:
                raise ValueError('malformed range in %s field of %r' % (field, expression))
            start = _parse_int(parts[0], field, expression)
            end = _parse_int(parts[1], field, expression)
            if start > end:
                raise ValueError('reversed range in %s field of %r' % (field, expression))
        else:
            if has_step:
                raise ValueError('step requires * or a range in %s field of %r' % (field, expression))
            start = _parse_int(base, field, expression)
            end = start
        if start < low or end > high:
            raise ValueError('value out of range %d-%d in %s field of %r' % (low, high, field, expression))
        values.update(range(start, end + 1, step))
    return tuple(sorted(values))


class CronExpression:
    """A parsed five-field cron expression that computes future run times."""

    def __init__(self, expression: str) -> None:
        """Parse the expression; raise ValueError if it is invalid."""
        if not isinstance(expression, str):
            raise ValueError('cron expression must be a string')
        fields = expression.split()
        if len(fields) != 5:
            raise ValueError('cron expression must have exactly 5 fields, got %d' % len(fields))
        self.expression: str = ' '.join(fields)
        parsed = []
        for raw, (name, low, high) in zip(fields, _FIELD_SPECS):
            parsed.append(_parse_field(raw, low, high, name, expression))
        self._minutes: Tuple[int, ...] = parsed[0]
        self._hours: Tuple[int, ...] = parsed[1]
        self._days: Tuple[int, ...] = parsed[2]
        self._months: Tuple[int, ...] = parsed[3]
        self._weekdays: Tuple[int, ...] = parsed[4]
        self._dom_star: bool = fields[2] == '*'
        self._dow_star: bool = fields[4] == '*'

    def __repr__(self) -> str:
        return 'CronExpression(%r)' % self.expression

    def _day_matches(self, day: date) -> bool:
        """Return True if the calendar day satisfies the day and month fields."""
        if day.month not in self._months:
            return False
        dom_ok = day.day in self._days
        dow_ok = (day.isoweekday() % 7) in self._weekdays
        if self._dom_star and self._dow_star:
            return True
        if self._dom_star:
            return dow_ok
        if self._dow_star:
            return dom_ok
        return dom_ok or dow_ok

    @staticmethod
    def _validate_start(start: object) -> None:
        if not isinstance(start, datetime):
            raise ValueError('start must be a datetime instance')
        if start.tzinfo is not None:
            raise ValueError('start must be a naive datetime (tzinfo None)')

    def next_after(self, start: datetime) -> datetime:
        """Return the first run time strictly after start, with seconds zeroed.

        Raises ValueError if the start is invalid or no match exists within the
        bounded search horizon (for example '0 0 31 2 *').
        """
        self._validate_start(start)
        try:
            candidate = start.replace(second=0, microsecond=0) + timedelta(minutes=1)
            base_day = candidate.date()
            for offset in range(_SEARCH_HORIZON_DAYS):
                day = base_day + timedelta(days=offset)
                if not self._day_matches(day):
                    continue
                for hour in self._hours:
                    if offset == 0 and hour < candidate.hour:
                        continue
                    for minute in self._minutes:
                        if offset == 0 and hour == candidate.hour and minute < candidate.minute:
                            continue
                        return datetime.combine(day, time(hour, minute))
        except OverflowError:
            raise ValueError('no matching run time within the representable datetime range')
        raise ValueError('no matching run time for %r within %d days' % (self.expression, _SEARCH_HORIZON_DAYS))

    def next_times(self, start: datetime, n: int) -> List[datetime]:
        """Return a list of exactly n strictly increasing naive run times after start.

        Raises ValueError if n is not a non-negative integer, if start is invalid,
        or if the expression has no match within the search horizon.
        """
        self._validate_start(start)
        if isinstance(n, bool) or not isinstance(n, int):
            raise ValueError('n must be an integer')
        if n < 0:
            raise ValueError('n must be non-negative')
        results: List[datetime] = []
        current = start
        for _ in range(n):
            current = self.next_after(current)
            results.append(current)
        return results
