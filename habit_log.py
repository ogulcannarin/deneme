import re
import sqlite3
from datetime import date
from typing import Any, Optional

_DATE_PATTERN = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')

_SCHEMA = (
    'CREATE TABLE IF NOT EXISTS habits ('
    'name TEXT PRIMARY KEY, '
    'weekdays TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS marks ('
    'name TEXT NOT NULL, '
    'day TEXT NOT NULL, '
    'PRIMARY KEY (name, day))',
)


def parse_day(value: Any) -> date:
    if not isinstance(value, str) or _DATE_PATTERN.fullmatch(value) is None:
        raise ValueError('date must be a YYYY-MM-DD string, got ' + repr(value))
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError('not a real calendar date: ' + repr(value)) from exc


def _count_planned(first: int, last: int, planned: list[int]) -> int:
    # Ordinal n has weekday (n + 6) % 7 (ordinal 1 is Monday 0001-01-01).
    total = 0
    for wd in planned:
        n0 = first + ((wd - (first + 6)) % 7)
        if n0 <= last:
            total += (last - n0) // 7 + 1
    return total


def _has_planned_between(prev: date, cur: date, planned: list[int]) -> bool:
    gap = cur.toordinal() - prev.toordinal() - 1
    for k in range(1, min(gap, 7) + 1):
        if date.fromordinal(prev.toordinal() + k).weekday() in planned:
            return True
    return False


class HabitLog:
    def __init__(self, path: str) -> None:
        self._conn: Optional[sqlite3.Connection] = sqlite3.connect(path, check_same_thread=False)
        for statement in _SCHEMA:
            self._conn.execute(statement)
        self._conn.commit()

    def _connection(self) -> sqlite3.Connection:
        if self._conn is None:
            raise sqlite3.ProgrammingError('HabitLog is closed')
        return self._conn

    def _planned(self, name: str) -> list[int]:
        row = self._connection().execute(
            'SELECT weekdays FROM habits WHERE name = ?', (name,)
        ).fetchone()
        if row is None:
            raise KeyError(name)
        return [int(part) for part in row[0].split(',')]

    def add(self, name: str, weekdays: list[int]) -> None:
        conn = self._connection()
        values = list(weekdays)
        if not values:
            raise ValueError('weekdays must not be empty')
        for value in values:
            if isinstance(value, bool) or not isinstance(value, int) or not 0 <= value <= 6:
                raise ValueError('weekday must be an int from 0 to 6, got ' + repr(value))
        if len(set(values)) != len(values):
            raise ValueError('weekdays must not repeat')
        if conn.execute('SELECT 1 FROM habits WHERE name = ?', (name,)).fetchone() is not None:
            raise ValueError('habit already exists: ' + repr(name))
        stored = ','.join(str(value) for value in sorted(values))
        try:
            conn.execute('INSERT INTO habits (name, weekdays) VALUES (?, ?)', (name, stored))
        except sqlite3.IntegrityError as exc:
            raise ValueError('habit already exists: ' + repr(name)) from exc
        conn.commit()

    def habits(self) -> list[str]:
        rows = self._connection().execute('SELECT name FROM habits').fetchall()
        return sorted(row[0] for row in rows)

    def check(self, name: str, day: str) -> bool:
        planned = self._planned(name)
        target = parse_day(day)
        if target.weekday() not in planned:
            raise ValueError('habit ' + repr(name) + ' is not planned on ' + day)
        conn = self._connection()
        try:
            conn.execute(
                'INSERT INTO marks (name, day) VALUES (?, ?)', (name, target.isoformat())
            )
        except sqlite3.IntegrityError:
            return False
        conn.commit()
        return True

    def uncheck(self, name: str, day: str) -> bool:
        planned = self._planned(name)
        target = parse_day(day)
        if target.weekday() not in planned:
            return False
        conn = self._connection()
        cursor = conn.execute(
            'DELETE FROM marks WHERE name = ? AND day = ?', (name, target.isoformat())
        )
        conn.commit()
        return cursor.rowcount > 0

    def streak(self, name: str, today: str) -> int:
        planned = self._planned(name)
        today_day = parse_day(today)
        rows = self._connection().execute(
            'SELECT day FROM marks WHERE name = ? AND day <= ?',
            (name, today_day.isoformat()),
        ).fetchall()
        done = set(row[0] for row in rows)
        count = 0
        ordinal = today_day.toordinal()
        while ordinal >= 1:
            current = date.fromordinal(ordinal)
            if current.weekday() in planned:
                if current.isoformat() in done:
                    count += 1
                elif current == today_day:
                    pass
                else:
                    break
            ordinal -= 1
        return count

    def longest(self, name: str) -> int:
        planned = self._planned(name)
        rows = self._connection().execute(
            'SELECT day FROM marks WHERE name = ? ORDER BY day', (name,)
        ).fetchall()
        best = 0
        run = 0
        prev: Optional[date] = None
        for row in rows:
            cur = date.fromisoformat(row[0])
            if prev is not None and not _has_planned_between(prev, cur, planned):
                run += 1
            else:
                run = 1
            if run > best:
                best = run
            prev = cur
        return best

    def rate(self, name: str, start: str, end: str) -> Optional[float]:
        planned = self._planned(name)
        first_day = parse_day(start)
        last_day = parse_day(end)
        if last_day < first_day:
            raise ValueError('end must not be before start')
        planned_total = _count_planned(first_day.toordinal(), last_day.toordinal(), planned)
        if planned_total == 0:
            return None
        row = self._connection().execute(
            'SELECT COUNT(*) FROM marks WHERE name = ? AND day >= ? AND day <= ?',
            (name, first_day.isoformat(), last_day.isoformat()),
        ).fetchone()
        return row[0] / planned_total

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
