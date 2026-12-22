"""Birthday storage with JSON persistence and upcoming-birthday lookup."""

from __future__ import annotations

import calendar
import json
import os
import re
import tempfile
from datetime import date, datetime, timedelta
from typing import Any, Union

_DATE_RE = re.compile(r'([0-9]{2})[.]([0-9]{2})[.]([0-9]{4})')


class BirthdayFileError(ValueError):
    '''The storage file exists but does not contain a valid birthday book.'''


def parse_birthday(text: str) -> date:
    '''Parse a DD.MM.YYYY string, rejecting malformed and impossible dates.'''
    if not isinstance(text, str):
        raise ValueError('birthday must be a DD.MM.YYYY string')
    match = _DATE_RE.fullmatch(text.strip())
    if match is None:
        raise ValueError(f'invalid date {text!r}: expected DD.MM.YYYY')
    day, month, year = (int(part) for part in match.groups())
    return date(year, month, day)


def format_birthday(value: date) -> str:
    '''Format a date as DD.MM.YYYY.'''
    return f'{value.day:02d}.{value.month:02d}.{value.year:04d}'


def _occurrence_in_year(birthday: date, year: int) -> date:
    if birthday.month == 2 and birthday.day == 29 and not calendar.isleap(year):
        return date(year, 2, 28)
    return date(year, birthday.month, birthday.day)


def next_occurrence(birthday: date, today: date) -> date:
    '''Return the first birthday on or after today.

    A 29 February birthday is celebrated on 28 February in common years.
    '''
    candidate = _occurrence_in_year(birthday, today.year)
    if candidate < today:
        candidate = _occurrence_in_year(birthday, today.year + 1)
    return candidate


def _clean_name(name: Any) -> str:
    if not isinstance(name, str):
        raise ValueError('name must be a string')
    cleaned = ' '.join(name.split())
    if not cleaned:
        raise ValueError('name must not be empty')
    return cleaned


def _decode_entries(payload: Any, source: str) -> list[tuple[str, date]]:
    if not isinstance(payload, dict) or not isinstance(payload.get('birthdays'), list):
        raise BirthdayFileError(source + ": expected an object with a 'birthdays' list")
    entries: list[tuple[str, date]] = []
    for index, item in enumerate(payload['birthdays']):
        if not isinstance(item, dict):
            raise BirthdayFileError(f'{source}: entry {index} is not an object')
        name = item.get('name')
        raw_date = item.get('date')
        if not isinstance(name, str) or not name.strip():
            raise BirthdayFileError(f'{source}: entry {index} has no valid name')
        if not isinstance(raw_date, str):
            raise BirthdayFileError(f'{source}: entry {index} has no valid date')
        try:
            value = date.fromisoformat(raw_date)
        except ValueError as exc:
            raise BirthdayFileError(
                f'{source}: entry {index} has an invalid date {raw_date!r}'
            ) from exc
        entries.append((name.strip(), value))
    return entries


class BirthdayBook:
    '''Keeps (name, birthday) records in a JSON file, rewritten atomically on every change.'''

    def __init__(self, path: Union[str, os.PathLike]) -> None:
        self._path = os.fspath(path)
        self._entries: list[tuple[str, date]] = []
        self._load()

    def _load(self) -> None:
        if not os.path.exists(self._path):
            return
        with open(self._path, 'r', encoding='utf-8') as handle:
            text = handle.read()
        if not text.strip():
            return
        try:
            payload: Any = json.loads(text)
        except json.JSONDecodeError as exc:
            raise BirthdayFileError(f'{self._path} is not valid JSON: {exc}') from exc
        self._entries = _decode_entries(payload, self._path)

    def _save(self) -> None:
        directory = os.path.dirname(os.path.abspath(self._path))
        os.makedirs(directory, exist_ok=True)
        payload = {
            'birthdays': [
                {'name': name, 'date': value.isoformat()}
                for name, value in self._entries
            ]
        }
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix='birthdays-', suffix='.tmp')
        with os.fdopen(fd, 'w', encoding='utf-8') as handle:
            json.dump(payload, handle, ensure_ascii=False, indent=2)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, self._path)

    def add(self, name: str, birthday: Union[str, date]) -> None:
        '''Record a friend's name and birthday, then persist the book.'''
        clean_name = _clean_name(name)
        if isinstance(birthday, datetime):
            birthday = birthday.date()
        if isinstance(birthday, date):
            value = birthday
        elif isinstance(birthday, str):
            value = parse_birthday(birthday)
        else:
            raise ValueError('birthday must be a DD.MM.YYYY string or a date')
        self._entries.append((clean_name, value))
        try:
            self._save()
        except OSError:
            self._entries.pop()
            raise

    def all(self) -> list[tuple[str, date]]:
        '''Return all records as (name, birthday) tuples in insertion order.'''
        return list(self._entries)

    def upcoming(self, today: date, days: int = 30) -> list[tuple[str, date]]:
        '''Return (name, birthday) for birthdays in [today, today + days], nearest first.'''
        if isinstance(today, datetime):
            today = today.date()
        if not isinstance(today, date):
            raise ValueError('today must be a date')
        if isinstance(days, bool) or not isinstance(days, int) or days < 0:
            raise ValueError('days must be a non-negative integer')
        try:
            end = today + timedelta(days=days)
        except OverflowError as exc:
            raise ValueError('days is too large') from exc
        hits: list[tuple[date, str, date]] = []
        for name, birthday in self._entries:
            nxt = next_occurrence(birthday, today)
            if nxt <= end:
                hits.append((nxt, name, birthday))
        hits.sort(key=lambda item: (item[0], item[1]))
        return [(name, birthday) for _, name, birthday in hits]
