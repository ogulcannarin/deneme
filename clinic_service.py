'''Domain service for clinic appointments backed by SQLite.

All business rules live in this module; the HTTP layer only translates the
exceptions raised here into status codes. Datetimes are naive local datetimes
and 'now' comes from an injectable clock so that tests can fix the time.

Thread safety: the shared ':memory:' connection is only used from the thread
that runs the service calls. The FastAPI routes are async, so they run on the
event-loop thread. File databases open a short-lived connection per call.
'''

from __future__ import annotations

import datetime
import os
import sqlite3
from collections.abc import Callable, Iterator, Sequence
from contextlib import contextmanager
from typing import Any, Optional, Union

SCHEMA_VERSION = 1
SLOT_MINUTES = 30
SLOT_DURATION = datetime.timedelta(minutes=SLOT_MINUTES)
STATUS_BOOKED = 'booked'
STATUS_CANCELLED = 'cancelled'

_SCHEMA_STATEMENTS = (
    '''CREATE TABLE IF NOT EXISTS doctors (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )''',
    '''CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL
    )''',
    '''CREATE TABLE IF NOT EXISTS working_intervals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER NOT NULL REFERENCES doctors (id) ON DELETE CASCADE,
        weekday INTEGER NOT NULL CHECK (weekday BETWEEN 0 AND 6),
        start_minute INTEGER NOT NULL,
        end_minute INTEGER NOT NULL,
        CHECK (start_minute >= 0 AND start_minute < end_minute AND end_minute <= 1440)
    )''',
    '''CREATE INDEX IF NOT EXISTS ix_working_intervals_doctor_day
        ON working_intervals (doctor_id, weekday)
    ''',
    '''CREATE TABLE IF NOT EXISTS appointments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        doctor_id INTEGER NOT NULL REFERENCES doctors (id),
        patient_id INTEGER NOT NULL REFERENCES patients (id),
        starts_at TEXT NOT NULL,
        ends_at TEXT NOT NULL,
        status TEXT NOT NULL CHECK (status IN ('booked', 'cancelled'))
    )''',
    '''CREATE UNIQUE INDEX IF NOT EXISTS uq_booked_doctor_start
        ON appointments (doctor_id, starts_at)
        WHERE status = 'booked'
    ''',
    '''CREATE UNIQUE INDEX IF NOT EXISTS uq_booked_patient_start
        ON appointments (patient_id, starts_at)
        WHERE status = 'booked'
    ''',
)

_APPOINTMENT_SELECT = (
    'SELECT id, doctor_id, patient_id, starts_at, ends_at, status FROM appointments'
)

Clock = Callable[[], datetime.datetime]


class ValidationError(ValueError):
    '''Invalid input or a business-rule violation; maps to HTTP 422.'''


class NotFoundError(KeyError):
    '''Unknown entity identifier; maps to HTTP 404.'''

    def __str__(self) -> str:
        '''Return the message without the extra quoting KeyError adds.'''
        if self.args:
            return str(self.args[0])
        return 'not found'


class ConflictError(RuntimeError):
    '''Overlapping booking or invalid state transition; maps to HTTP 409.'''


def _default_clock() -> datetime.datetime:
    '''Return the current naive local time.'''
    return datetime.datetime.now()


def _resolve_clock(clock: Any) -> Clock:
    '''Turn the clock argument into a zero-argument callable.'''
    if clock is None:
        return _default_clock
    if isinstance(clock, datetime.datetime):
        fixed = clock
        return lambda: fixed
    if callable(clock):
        return clock
    raise TypeError('clock must be callable or a datetime.datetime instance')


def _naive_local(value: datetime.datetime) -> datetime.datetime:
    '''Convert an aware datetime to naive local time; naive values are kept.'''
    if value.tzinfo is None:
        return value
    return value.astimezone().replace(tzinfo=None)


def _parse_starts_at(value: Any) -> datetime.datetime:
    '''Parse a booking start. Timezone offsets and sub-minute parts are rejected.'''
    if isinstance(value, str):
        try:
            parsed = datetime.datetime.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValidationError('starts_at must be an ISO 8601 datetime') from exc
    elif isinstance(value, datetime.datetime):
        parsed = value
    else:
        raise ValidationError('starts_at must be an ISO 8601 datetime')
    if parsed.tzinfo is not None:
        raise ValidationError('starts_at must be a naive local datetime without a timezone offset')
    if parsed.second or parsed.microsecond:
        raise ValidationError('starts_at must be on a whole minute')
    return parsed


def _coerce_moment(value: Any) -> datetime.datetime:
    '''Parse a reference moment (ISO string or datetime) and return naive local time.'''
    if isinstance(value, str):
        try:
            parsed = datetime.datetime.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValidationError('now must be an ISO 8601 datetime') from exc
    elif isinstance(value, datetime.datetime):
        parsed = value
    else:
        raise ValidationError('now must be an ISO 8601 datetime')
    return _naive_local(parsed)


def _parse_day(value: Any) -> datetime.date:
    '''Parse a calendar day given as a date, datetime or YYYY-MM-DD string.'''
    if isinstance(value, datetime.datetime):
        return value.date()
    if isinstance(value, datetime.date):
        return value
    if isinstance(value, str):
        try:
            return datetime.date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValidationError('date must be in YYYY-MM-DD format') from exc
    raise ValidationError('date must be in YYYY-MM-DD format')


def _coerce_time(value: Any, field: str) -> datetime.time:
    '''Accept a time or an HH:MM / HH:MM:SS string on whole minutes, no offset.'''
    if isinstance(value, str):
        try:
            value = datetime.time.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValidationError(f'{field} must be a time in HH:MM format') from exc
    if not isinstance(value, datetime.time):
        raise ValidationError(f'{field} must be a time in HH:MM format')
    if value.tzinfo is not None:
        raise ValidationError(f'{field} must not contain a timezone offset')
    if value.second or value.microsecond:
        raise ValidationError(f'{field} must be on a whole minute')
    return value


def _validate_id(value: Any, field: str) -> int:
    '''Ensure an identifier is a plain integer.'''
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError(f'{field} must be an integer')
    return value


def _validate_name(value: Any, kind: str) -> str:
    '''Ensure a person name is a non-blank string; the value is stored unchanged.'''
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f'{kind} name must be a non-empty string')
    return value


def _validate_weekday(value: Any) -> int:
    '''Ensure a weekday is an integer between 0 (Monday) and 6 (Sunday).'''
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValidationError('weekday must be an integer between 0 and 6')
    if value < 0 or value > 6:
        raise ValidationError('weekday must be between 0 (Monday) and 6 (Sunday)')
    return value


def _normalize_intervals(intervals: Any) -> list[tuple[int, int]]:
    '''Validate (start, end) pairs and return sorted (start_minute, end_minute) spans.'''
    try:
        items = list(intervals)
    except TypeError as exc:
        raise ValidationError('intervals must be a list of (start, end) pairs') from exc
    spans: list[tuple[int, int]] = []
    for item in items:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValidationError('each interval must be a (start, end) pair')
        start = _coerce_time(item[0], 'start')
        end = _coerce_time(item[1], 'end')
        start_minute = start.hour * 60 + start.minute
        end_minute = end.hour * 60 + end.minute
        if start_minute >= end_minute:
            raise ValidationError('interval start must be before its end')
        spans.append((start_minute, end_minute))
    spans.sort()
    for previous, current in zip(spans, spans[1:]):
        if current[0] < previous[1]:
            raise ValidationError('working intervals on the same weekday must not overlap')
    return spans


def _fmt_minutes(minutes: int) -> str:
    '''Format minutes since midnight as HH:MM.'''
    return f'{minutes // 60:02d}:{minutes % 60:02d}'


def _to_db(value: datetime.datetime) -> str:
    '''Serialise a naive datetime for storage; the format sorts chronologically.'''
    return value.isoformat(timespec='seconds')


def _appointment_dict(row: sqlite3.Row) -> dict[str, Any]:
    '''Convert an appointment row into a plain dictionary.'''
    return {
        'id': int(row['id']),
        'doctor_id': int(row['doctor_id']),
        'patient_id': int(row['patient_id']),
        'starts_at': row['starts_at'],
        'ends_at': row['ends_at'],
        'status': row['status'],
    }


class _Store:
    '''Thin SQLite access layer: connections, transactions and schema setup.

    A shared ':memory:' connection is used by the service thread only. File
    databases get a fresh connection per call.
    '''

    def __init__(self, path: str) -> None:
        '''Open the store at path and make sure the schema is current.'''
        self._path = path
        self._shared: Optional[sqlite3.Connection] = None
        if path == ':memory:':
            self._shared = self._open()
        self._init_schema()

    def _open(self) -> sqlite3.Connection:
        '''Open a new connection with row access by name and foreign keys enabled.'''
        conn = sqlite3.connect(
            self._path,
            timeout=30.0,
            isolation_level=None,
            check_same_thread=False,
        )
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        return conn

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        '''Yield a connection; the shared in-memory one is reused.'''
        if self._shared is not None:
            yield self._shared
            return
        conn = self._open()
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        '''Run the block inside BEGIN IMMEDIATE so writers are serialised.'''
        with self.connect() as conn:
            conn.execute('BEGIN IMMEDIATE')
            try:
                yield conn
            except BaseException:
                conn.execute('ROLLBACK')
                raise
            conn.execute('COMMIT')

    def _init_schema(self) -> None:
        '''Create or verify the schema using PRAGMA user_version.'''
        with self.transaction() as conn:
            version = int(conn.execute('PRAGMA user_version').fetchone()[0])
            if version > SCHEMA_VERSION:
                raise RuntimeError('database schema is newer than this application supports')
            if version < SCHEMA_VERSION:
                for statement in _SCHEMA_STATEMENTS:
                    conn.execute(statement)
                conn.execute(f'PRAGMA user_version = {SCHEMA_VERSION}')


class ClinicService:
    '''Business logic for doctors, patients, working hours and appointments.'''

    def __init__(self, db_path: Union[str, os.PathLike], *, clock: Any = None) -> None:
        '''Open (or create) the SQLite database at db_path.

        clock is a zero-argument callable returning a naive local datetime, or a
        fixed datetime. It defaults to the local system time.
        '''
        self._clock: Clock = _resolve_clock(clock)
        self._store = _Store(os.fspath(db_path))

    def _now(self) -> datetime.datetime:
        '''Return the current naive local time from the injected clock.'''
        value = self._clock()
        if not isinstance(value, datetime.datetime):
            raise TypeError('clock must return a datetime.datetime')
        return _naive_local(value)

    # ------------------------------------------------------------------ helpers

    @staticmethod
    def _require_doctor(conn: sqlite3.Connection, doctor_id: int) -> sqlite3.Row:
        '''Return the doctor row or raise NotFoundError.'''
        row = conn.execute('SELECT id, name FROM doctors WHERE id = ?', (doctor_id,)).fetchone()
        if row is None:
            raise NotFoundError(f'doctor {doctor_id} not found')
        return row

    @staticmethod
    def _require_patient(conn: sqlite3.Connection, patient_id: int) -> sqlite3.Row:
        '''Return the patient row or raise NotFoundError.'''
        row = conn.execute('SELECT id, name FROM patients WHERE id = ?', (patient_id,)).fetchone()
        if row is None:
            raise NotFoundError(f'patient {patient_id} not found')
        return row

    @staticmethod
    def _intervals_for(conn: sqlite3.Connection, doctor_id: int, weekday: int) -> list[tuple[int, int]]:
        '''Return the (start_minute, end_minute) working spans of a doctor on a weekday.'''
        rows = conn.execute(
            'SELECT start_minute, end_minute FROM working_intervals '
            'WHERE doctor_id = ? AND weekday = ? ORDER BY start_minute',
            (doctor_id, weekday),
        ).fetchall()
        return [(int(row['start_minute']), int(row['end_minute'])) for row in rows]

    def _check_working_hours(self, conn: sqlite3.Connection, doctor_id: int, start: datetime.datetime) -> None:
        '''Require the 30-minute slot to lie inside one working interval on the grid.'''
        intervals = self._intervals_for(conn, doctor_id, start.weekday())
        if not intervals:
            raise ValidationError('doctor has no working hours on this day')
        minute = start.hour * 60 + start.minute
        misaligned = False
        for interval_start, interval_end in intervals:
            if interval_start <= minute and minute + SLOT_MINUTES <= interval_end:
                if (minute - interval_start) % SLOT_MINUTES == 0:
                    return
                misaligned = True
        if misaligned:
            raise ValidationError('starts_at is not on the 30-minute grid of a working interval')
        raise ValidationError('starts_at is outside the doctor working hours')

    @staticmethod
    def _overlap_exists(
        conn: sqlite3.Connection,
        owner_column: str,
        owner_id: int,
        start: datetime.datetime,
        end: datetime.datetime,
    ) -> bool:
        '''Return True if a booked appointment of the owner overlaps [start, end).'''
        if owner_column not in ('doctor_id', 'patient_id'):
            raise ValueError('unsupported owner column')
        row = conn.execute(
            f'SELECT id FROM appointments WHERE {owner_column} = ? AND status = ? '
            'AND starts_at < ? AND ends_at > ? LIMIT 1',
            (owner_id, STATUS_BOOKED, _to_db(end), _to_db(start)),
        ).fetchone()
        return row is not None

    # --------------------------------------------------------- doctors & patients

    def register_doctor(self, name: str) -> dict[str, Any]:
        '''Register a doctor and return a dictionary with id and name.'''
        clean_name = _validate_name(name, 'doctor')
        with self._store.transaction() as conn:
            cursor = conn.execute('INSERT INTO doctors (name) VALUES (?)', (clean_name,))
            new_id = int(cursor.lastrowid)
        return {'id': new_id, 'name': clean_name}

    def list_doctors(self) -> list[dict[str, Any]]:
        '''Return all registered doctors ordered by id.'''
        with self._store.connect() as conn:
            rows = conn.execute('SELECT id, name FROM doctors ORDER BY id').fetchall()
        return [{'id': int(row['id']), 'name': row['name']} for row in rows]

    def get_doctor(self, doctor_id: int) -> dict[str, Any]:
        '''Return one doctor with the weekly working hours.

        Raises NotFoundError for an unknown doctor.
        '''
        doc_id = _validate_id(doctor_id, 'doctor_id')
        with self._store.connect() as conn:
            row = self._require_doctor(conn, doc_id)
            hour_rows = conn.execute(
                'SELECT weekday, start_minute, end_minute FROM working_intervals '
                'WHERE doctor_id = ? ORDER BY weekday, start_minute',
                (doc_id,),
            ).fetchall()
        working_hours = [
            {
                'weekday': int(hour['weekday']),
                'start': _fmt_minutes(int(hour['start_minute'])),
                'end': _fmt_minutes(int(hour['end_minute'])),
            }
            for hour in hour_rows
        ]
        return {'id': int(row['id']), 'name': row['name'], 'working_hours': working_hours}

    def set_working_hours(
        self,
        doctor_id: int,
        weekday: int,
        intervals: Sequence[tuple[Any, Any]],
    ) -> dict[str, Any]:
        '''Replace the working intervals of one doctor on one weekday.

        Other weekdays are left untouched. An empty list clears the day.
        Raises ValidationError for a bad weekday, bad or overlapping intervals and
        NotFoundError for an unknown doctor.
        '''
        day = _validate_weekday(weekday)
        doc_id = _validate_id(doctor_id, 'doctor_id')
        spans = _normalize_intervals(intervals)
        with self._store.transaction() as conn:
            self._require_doctor(conn, doc_id)
            conn.execute(
                'DELETE FROM working_intervals WHERE doctor_id = ? AND weekday = ?',
                (doc_id, day),
            )
            conn.executemany(
                'INSERT INTO working_intervals (doctor_id, weekday, start_minute, end_minute) '
                'VALUES (?, ?, ?, ?)',
                [(doc_id, day, start, end) for start, end in spans],
            )
        return {
            'doctor_id': doc_id,
            'weekday': day,
            'intervals': [
                {'start': _fmt_minutes(start), 'end': _fmt_minutes(end)} for start, end in spans
            ],
        }

    def register_patient(self, name: str) -> dict[str, Any]:
        '''Register a patient and return a dictionary with id and name.'''
        clean_name = _validate_name(name, 'patient')
        with self._store.transaction() as conn:
            cursor = conn.execute('INSERT INTO patients (name) VALUES (?)', (clean_name,))
            new_id = int(cursor.lastrowid)
        return {'id': new_id, 'name': clean_name}

    def list_patients(self) -> list[dict[str, Any]]:
        '''Return all registered patients ordered by id.'''
        with self._store.connect() as conn:
            rows = conn.execute('SELECT id, name FROM patients ORDER BY id').fetchall()
        return [{'id': int(row['id']), 'name': row['name']} for row in rows]

    def get_patient(self, patient_id: int) -> dict[str, Any]:
        '''Return one patient. Raises NotFoundError for an unknown patient.'''
        pat_id = _validate_id(patient_id, 'patient_id')
        with self._store.connect() as conn:
            row = self._require_patient(conn, pat_id)
        return {'id': int(row['id']), 'name': row['name']}

    # ------------------------------------------------------------ availability

    def free_slots(self, doctor_id: int, day: Any) -> list[datetime.datetime]:
        '''List bookable 30-minute starts of a doctor on a given day.

        Starts that are already booked or lie before the current time are omitted.
        '''
        doc_id = _validate_id(doctor_id, 'doctor_id')
        target_day = _parse_day(day)
        now = self._now()
        day_start = datetime.datetime.combine(target_day, datetime.time())
        day_end = day_start + datetime.timedelta(days=1)
        with self._store.connect() as conn:
            self._require_doctor(conn, doc_id)
            intervals = self._intervals_for(conn, doc_id, target_day.weekday())
            booked_rows = conn.execute(
                'SELECT starts_at FROM appointments '
                'WHERE doctor_id = ? AND status = ? AND starts_at >= ? AND starts_at < ?',
                (doc_id, STATUS_BOOKED, _to_db(day_start), _to_db(day_end)),
            ).fetchall()
        booked = {datetime.datetime.fromisoformat(row['starts_at']) for row in booked_rows}
        slots: list[datetime.datetime] = []
        for interval_start, interval_end in intervals:
            minute = interval_start
            while minute + SLOT_MINUTES <= interval_end:
                candidate = day_start + datetime.timedelta(minutes=minute)
                if candidate >= now and candidate not in booked:
                    slots.append(candidate)
                minute += SLOT_MINUTES
        slots.sort()
        return slots

    # ------------------------------------------------------------ appointments

    def book(self, doctor_id: int, patient_id: int, starts_at: Any) -> dict[str, Any]:
        '''Book a 30-minute appointment and return it as a dictionary.

        Raises NotFoundError for unknown doctor or patient, ValidationError for
        invalid, past, off-grid or out-of-hours starts, and ConflictError for an
        overlap with another booking of the doctor or the patient.
        All checks and the insert run in one BEGIN IMMEDIATE transaction.
        '''
        doc_id = _validate_id(doctor_id, 'doctor_id')
        pat_id = _validate_id(patient_id, 'patient_id')
        start = _parse_starts_at(starts_at)
        now = self._now()
        end = start + SLOT_DURATION
        with self._store.transaction() as conn:
            self._require_doctor(conn, doc_id)
            self._require_patient(conn, pat_id)
            if start < now:
                raise ValidationError('starts_at is in the past')
            self._check_working_hours(conn, doc_id, start)
            if self._overlap_exists(conn, 'doctor_id', doc_id, start, end):
                raise ConflictError('doctor already has an appointment at this time')
            if self._overlap_exists(conn, 'patient_id', pat_id, start, end):
                raise ConflictError('patient already has an appointment at this time')
            try:
                cursor = conn.execute(
                    'INSERT INTO appointments (doctor_id, patient_id, starts_at, ends_at, status) '
                    'VALUES (?, ?, ?, ?, ?)',
                    (doc_id, pat_id, _to_db(start), _to_db(end), STATUS_BOOKED),
                )
            except sqlite3.IntegrityError as exc:
                raise ConflictError('time slot is already booked') from exc
            new_id = int(cursor.lastrowid)
            row = conn.execute(_APPOINTMENT_SELECT + ' WHERE id = ?', (new_id,)).fetchone()
        return _appointment_dict(row)

    def cancel(self, appointment_id: int) -> dict[str, Any]:
        '''Cancel a booked appointment; the row is kept with status cancelled.

        Raises NotFoundError for an unknown id and ConflictError if it is already
        cancelled.
        '''
        app_id = _validate_id(appointment_id, 'appointment_id')
        with self._store.transaction() as conn:
            row = conn.execute(_APPOINTMENT_SELECT + ' WHERE id = ?', (app_id,)).fetchone()
            if row is None:
                raise NotFoundError(f'appointment {app_id} not found')
            if row['status'] == STATUS_CANCELLED:
                raise ConflictError('appointment is already cancelled')
            conn.execute(
                'UPDATE appointments SET status = ? WHERE id = ?',
                (STATUS_CANCELLED, app_id),
            )
            row = conn.execute(_APPOINTMENT_SELECT + ' WHERE id = ?', (app_id,)).fetchone()
        return _appointment_dict(row)

    def patient_appointments(self, patient_id: int, now: Any = None) -> dict[str, list[dict[str, Any]]]:
        '''Split a patient appointments into past and upcoming lists.

        An appointment is past when its start is before the reference time (now
        from the clock by default). Cancelled rows stay in their time bucket.
        Raises NotFoundError for an unknown patient.
        '''
        pat_id = _validate_id(patient_id, 'patient_id')
        reference = self._now() if now is None else _coerce_moment(now)
        with self._store.connect() as conn:
            self._require_patient(conn, pat_id)
            rows = conn.execute(
                _APPOINTMENT_SELECT + ' WHERE patient_id = ? ORDER BY starts_at, id',
                (pat_id,),
            ).fetchall()
        past: list[dict[str, Any]] = []
        upcoming: list[dict[str, Any]] = []
        for row in rows:
            item = _appointment_dict(row)
            if datetime.datetime.fromisoformat(row['starts_at']) < reference:
                past.append(item)
            else:
                upcoming.append(item)
        return {'past': past, 'upcoming': upcoming}
