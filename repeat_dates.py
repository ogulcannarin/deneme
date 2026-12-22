"""Occurrence calculator for recurring agenda events (standard library only)."""

from __future__ import annotations

import calendar
import re
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Iterator, Optional

_WEEKDAYS: dict[str, int] = {
    'pzt': 0,
    'sal': 1,
    'çar': 2,
    'per': 3,
    'cum': 4,
    'cmt': 5,
    'paz': 6,
}
_DIGITS = re.compile(r'[0-9]+')


@dataclass(frozen=True)
class _Rule:
    kind: str
    step: int = 1
    weekdays: frozenset[int] = frozenset()
    limit: Optional[int] = None


def _parse_positive(text: str, label: str) -> int:
    if not isinstance(text, str) or not _DIGITS.fullmatch(text):
        raise ValueError(label + ' must be a positive integer, got ' + repr(text))
    value = int(text)
    if value < 1:
        raise ValueError(label + ' must be at least 1, got ' + repr(text))
    return value


def _parse(rule: str) -> _Rule:
    if not isinstance(rule, str):
        raise ValueError('rule must be a string')
    base = rule
    limit: Optional[int] = None
    if ' x ' in rule:
        base, _, limit_text = rule.partition(' x ')
        limit = _parse_positive(limit_text, 'K')
    if base == 'daily':
        return _Rule('daily', 1, frozenset(), limit)
    if base.startswith('daily/'):
        step = _parse_positive(base[len('daily/'):], 'N')
        return _Rule('daily', step, frozenset(), limit)
    if base.startswith('weekly:'):
        days: set[int] = set()
        for name in base[len('weekly:'):].split(','):
            if name not in _WEEKDAYS:
                raise ValueError('unknown weekday name: ' + repr(name))
            days.add(_WEEKDAYS[name])
        return _Rule('weekly', 1, frozenset(days), limit)
    if base == 'monthly':
        return _Rule('monthly', 1, frozenset(), limit)
    if base == 'monthly:last':
        return _Rule('monthly_last', 1, frozenset(), limit)
    if base == 'yearly':
        return _Rule('yearly', 1, frozenset(), limit)
    raise ValueError('unknown recurrence rule: ' + repr(rule))


def _check_date(value: object, label: str) -> None:
    if not isinstance(value, date):
        raise TypeError(label + ' must be a datetime.date')


def _shift(day: date, days: int) -> Optional[date]:
    try:
        return day + timedelta(days=days)
    except OverflowError:
        return None


def _daily(start: date, step: int) -> Iterator[date]:
    current: Optional[date] = start
    while current is not None:
        yield current
        current = _shift(current, step)


def _weekly(start: date, weekdays: frozenset[int]) -> Iterator[date]:
    current: Optional[date] = start
    while current is not None:
        if current.weekday() in weekdays:
            yield current
        current = _shift(current, 1)


def _monthly(start: date, last_day: bool) -> Iterator[date]:
    year, month = start.year, start.month
    while year <= date.max.year:
        last = calendar.monthrange(year, month)[1]
        day = last if last_day else start.day
        if day <= last:
            yield date(year, month, day)
        month += 1
        if month > 12:
            month = 1
            year += 1


def _yearly(start: date) -> Iterator[date]:
    year = start.year
    while year <= date.max.year:
        is_leap_day = start.month == 2 and start.day == 29
        if not is_leap_day or calendar.isleap(year):
            yield date(year, start.month, start.day)
        year += 1


def _generate(rule: _Rule, start: date) -> Iterator[date]:
    """Yield every unlimited occurrence on or after start, in increasing order."""
    if rule.kind == 'daily':
        yield from _daily(start, rule.step)
    elif rule.kind == 'weekly':
        yield from _weekly(start, rule.weekdays)
    elif rule.kind == 'monthly':
        yield from _monthly(start, last_day=False)
    elif rule.kind == 'monthly_last':
        yield from _monthly(start, last_day=True)
    else:
        yield from _yearly(start)


def occurrences(rule: str, start: date, until: date) -> list[date]:
    """Return the event dates between start and until (both inclusive)."""
    parsed = _parse(rule)
    _check_date(start, 'start')
    _check_date(until, 'until')
    if until < start:
        return []
    result: list[date] = []
    for day in _generate(parsed, start):
        if day > until:
            break
        result.append(day)
        if parsed.limit is not None and len(result) >= parsed.limit:
            break
    return result


def next_after(rule: str, start: date, day: date) -> Optional[date]:
    """Return the first occurrence strictly after day, or None if the series ends first."""
    parsed = _parse(rule)
    _check_date(start, 'start')
    _check_date(day, 'day')
    seen = 0
    for occurrence in _generate(parsed, start):
        seen += 1
        if parsed.limit is not None and seen > parsed.limit:
            return None
        if occurrence > day:
            return occurrence
    return None
