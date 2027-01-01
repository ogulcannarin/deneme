'''SQLite-backed hourly booking store for two half-size football pitches.'''
import sqlite3
from datetime import date, datetime

PITCHES = (1, 2)
FIRST_HOUR = 0
LAST_HOUR = 23

_SCHEMA = '''
CREATE TABLE IF NOT EXISTS bookings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pitch INTEGER NOT NULL,
    day TEXT NOT NULL,
    hour INTEGER NOT NULL,
    customer_name TEXT NOT NULL,
    price INTEGER NOT NULL,
    deposit INTEGER NOT NULL,
    UNIQUE (pitch, day, hour)
)
'''


def _require_int(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(label + ' must be an integer')
    return value


def _normalize_day(day: object) -> str:
    if isinstance(day, datetime):
        day = day.date()
    if isinstance(day, date):
        return day.isoformat()
    if isinstance(day, str):
        try:
            return date.fromisoformat(day).isoformat()
        except ValueError as exc:
            raise ValueError('day must be a date in YYYY-MM-DD form') from exc
    raise ValueError('day must be a date')


class Rental:
    '''Hourly bookings for two pitches, persisted in an SQLite file.'''

    def __init__(self, path: str) -> None:
        self._conn = sqlite3.connect(path, check_same_thread=False)
        with self._conn:
            self._conn.execute(_SCHEMA)

    def book(self, pitch: int, customer: str, day: date, hour: int, price: int, deposit: int) -> int:
        pitch_value = _require_int(pitch, 'pitch')
        if pitch_value not in PITCHES:
            raise ValueError('pitch must be 1 or 2')
        hour_value = _require_int(hour, 'hour')
        if not FIRST_HOUR <= hour_value <= LAST_HOUR:
            raise ValueError('hour must be between 0 and 23')
        if not isinstance(customer, str) or not customer.strip():
            raise ValueError('customer name must not be empty')
        price_value = _require_int(price, 'price')
        if price_value < 0:
            raise ValueError('price must not be negative')
        deposit_value = _require_int(deposit, 'deposit')
        if deposit_value < 0:
            raise ValueError('deposit must not be negative')
        day_text = _normalize_day(day)
        try:
            with self._conn:
                cursor = self._conn.execute(
                    'INSERT INTO bookings (pitch, day, hour, customer_name, price, deposit) '
                    'VALUES (?, ?, ?, ?, ?, ?)',
                    (pitch_value, day_text, hour_value, customer, price_value, deposit_value),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError('pitch is already booked at this day and hour') from exc
        return int(cursor.lastrowid)

    def schedule(self, day: date) -> list[tuple[int, int, int, str, int, int]]:
        day_text = _normalize_day(day)
        rows = self._conn.execute(
            'SELECT id, pitch, hour, customer_name, deposit, price FROM bookings '
            'WHERE day = ? ORDER BY pitch, hour',
            (day_text,),
        ).fetchall()
        result: list[tuple[int, int, int, str, int, int]] = []
        for booking_id, pitch, hour, name, deposit, price in rows:
            result.append((int(booking_id), int(pitch), int(hour), str(name), int(deposit), int(price) - int(deposit)))
        return result

    def balance(self, booking_id: int) -> int:
        key = _require_int(booking_id, 'booking id')
        row = self._conn.execute(
            'SELECT price, deposit FROM bookings WHERE id = ?',
            (key,),
        ).fetchone()
        if row is None:
            raise KeyError(key)
        price, deposit = row
        return int(price) - int(deposit)

    def cancel(self, booking_id: int) -> None:
        key = _require_int(booking_id, 'booking id')
        with self._conn:
            cursor = self._conn.execute('DELETE FROM bookings WHERE id = ?', (key,))
            if cursor.rowcount == 0:
                raise KeyError(key)

    def close(self) -> None:
        self._conn.close()

    def __enter__(self) -> 'Rental':
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        self.close()
