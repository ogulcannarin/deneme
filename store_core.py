"""Shared schema, helpers, candidate records and instructor/vehicle records.

This module also holds the lookups every other section uses. The section
mixins are combined into the Store class in store.py.
"""

import calendar
import sqlite3
from datetime import date, datetime, timedelta

LESSON_LENGTH = timedelta(hours=1)
TIME_FORMAT = '%Y-%m-%d %H:%M'
CLASH_ORDER = ('instructor', 'vehicle', 'candidate')

SCHEMA = (
    '''CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        required_hours INTEGER NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS instructors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS vehicles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        plate TEXT NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS lessons (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL REFERENCES candidates(id),
        instructor_id INTEGER NOT NULL REFERENCES instructors(id),
        vehicle_id INTEGER NOT NULL REFERENCES vehicles(id),
        starts_at TEXT NOT NULL,
        done INTEGER NOT NULL DEFAULT 0)''',
    '''CREATE TABLE IF NOT EXISTS exams (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL REFERENCES candidates(id),
        kind TEXT NOT NULL,
        passed INTEGER NOT NULL)''',
    '''CREATE TABLE IF NOT EXISTS installments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL REFERENCES candidates(id),
        amount INTEGER NOT NULL,
        due_date TEXT NOT NULL,
        paid_on TEXT)''',
)


def parse_when(when: str) -> datetime:
    '''Parse a lesson start written as YYYY-MM-DD HH:MM.

    Raises ValueError when the text is not in that format.
    '''
    if not isinstance(when, str):
        raise ValueError('invalid lesson time; expected YYYY-MM-DD HH:MM')
    try:
        return datetime.strptime(when.strip(), TIME_FORMAT)
    except ValueError:
        raise ValueError(
            f'invalid lesson time: {when}; expected YYYY-MM-DD HH:MM'
        ) from None


def add_months(first: date, months: int) -> date:
    '''Return the date the given number of months after first.

    The day is clipped to the last day of the target month when needed.
    '''
    index = first.month - 1 + months
    year = first.year + index // 12
    month = index % 12 + 1
    day = min(first.day, calendar.monthrange(year, month)[1])
    return date(year, month, day)


def clean_text(value: str, label: str) -> str:
    '''Return value without surrounding spaces.

    Raises ValueError when value is not a string or is blank.
    '''
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} must not be empty')
    return value.strip()


class BaseRecords:
    '''Shared lookups used by every section; subclasses use self._conn.'''

    _conn: sqlite3.Connection

    def _ensure_exists(self, table: str, row_id: int, label: str) -> None:
        '''Raise KeyError when no row with row_id exists in table.'''
        found = self._conn.execute(
            f'SELECT 1 FROM {table} WHERE id = ?', (row_id,)
        ).fetchone()
        if found is None:
            raise KeyError(f'unknown {label} {row_id}')

    def _required_hours(self, candidate_id: int) -> int:
        '''Return the required hours of a candidate; KeyError if unknown.'''
        row = self._conn.execute(
            'SELECT required_hours FROM candidates WHERE id = ?',
            (candidate_id,),
        ).fetchone()
        if row is None:
            raise KeyError(f'unknown candidate {candidate_id}')
        return int(row[0])


class CandidateMixin(BaseRecords):
    '''Candidate records and the remaining-hours calculation.'''

    def add_candidate(self, name: str, required_hours: int) -> int:
        '''Register a candidate with their required hours and return the new id.'''
        clean_name = clean_text(name, 'candidate name')
        if not isinstance(required_hours, int) or required_hours < 0:
            raise ValueError('required hours must be a whole number, 0 or more')
        with self._conn:
            cursor = self._conn.execute(
                'INSERT INTO candidates (name, required_hours) VALUES (?, ?)',
                (clean_name, required_hours),
            )
        return int(cursor.lastrowid)

    def list_candidates(self) -> list[tuple[int, str]]:
        '''Return (id, name) pairs for all candidates in id order.'''
        rows = self._conn.execute(
            'SELECT id, name FROM candidates ORDER BY id'
        ).fetchall()
        return [(int(row_id), name) for row_id, name in rows]

    def remaining_hours(self, candidate_id: int) -> int:
        '''Return required hours minus the candidate's done lessons.

        Raises KeyError when the candidate does not exist.
        '''
        required = self._required_hours(candidate_id)
        done = self._conn.execute(
            'SELECT COUNT(*) FROM lessons WHERE candidate_id = ? AND done = 1',
            (candidate_id,),
        ).fetchone()[0]
        return max(0, required - int(done))


class FleetMixin(BaseRecords):
    '''Instructor and vehicle records.'''

    def add_instructor(self, name: str) -> int:
        '''Register an instructor and return the new id.'''
        clean_name = clean_text(name, 'instructor name')
        with self._conn:
            cursor = self._conn.execute(
                'INSERT INTO instructors (name) VALUES (?)', (clean_name,)
            )
        return int(cursor.lastrowid)

    def list_instructors(self) -> list[tuple[int, str]]:
        '''Return (id, name) pairs for all instructors in id order.'''
        rows = self._conn.execute(
            'SELECT id, name FROM instructors ORDER BY id'
        ).fetchall()
        return [(int(row_id), name) for row_id, name in rows]

    def add_vehicle(self, plate: str) -> int:
        '''Register a vehicle by plate and return the new id.'''
        clean_plate = clean_text(plate, 'vehicle plate')
        with self._conn:
            cursor = self._conn.execute(
                'INSERT INTO vehicles (plate) VALUES (?)', (clean_plate,)
            )
        return int(cursor.lastrowid)

    def list_vehicles(self) -> list[tuple[int, str]]:
        '''Return (id, plate) pairs for all vehicles in id order.'''
        rows = self._conn.execute(
            'SELECT id, plate FROM vehicles ORDER BY id'
        ).fetchall()
        return [(int(row_id), plate) for row_id, plate in rows]
