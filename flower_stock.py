'''Flower batch stock in SQLite: arrivals, remaining shelf life and oldest-first use.'''
from __future__ import annotations

import math
import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timedelta
from typing import Any, Iterator, List, Optional, Tuple, Union

DateLike = Union[date, str]
DayRow = Tuple[str, int, int, date]

SCHEMA = '''
CREATE TABLE IF NOT EXISTS batches (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    flower TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL,
    arrival TEXT NOT NULL,
    shelf_days INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS recipes (
    name TEXT NOT NULL,
    flower TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    PRIMARY KEY (name, flower)
);
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    bouquet TEXT NOT NULL,
    price REAL NOT NULL,
    day TEXT NOT NULL,
    profit REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer TEXT NOT NULL,
    bouquet TEXT NOT NULL,
    delivery TEXT NOT NULL,
    price REAL NOT NULL,
    delivered INTEGER NOT NULL DEFAULT 0,
    delivered_on TEXT,
    profit REAL
);
'''


def open_connection(path: Any) -> sqlite3.Connection:
    '''Open the shared database file in autocommit mode, usable from any thread.'''
    return sqlite3.connect(str(path), check_same_thread=False, isolation_level=None)


def init_schema(conn: sqlite3.Connection) -> None:
    '''Create all tables if they do not exist yet.'''
    conn.executescript(SCHEMA)


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    '''Run the enclosed statements atomically; roll back on any exception.'''
    conn.execute('BEGIN IMMEDIATE')
    try:
        yield conn
    except BaseException:
        conn.execute('ROLLBACK')
        raise
    conn.execute('COMMIT')


def to_date(value: Any) -> date:
    '''Accept a date, a datetime or an ISO text (YYYY-MM-DD) and return a date.'''
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value.strip())
        except ValueError as exc:
            raise ValueError(f'invalid date: {value}') from exc
    raise ValueError(f'invalid date: {value!r}')


def check_name(value: Any, label: str) -> str:
    '''Return the stripped text of a non-empty name.'''
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} must be a non-empty text')
    return value.strip()


def check_int(value: Any, label: str, minimum: Optional[int] = None) -> int:
    '''Return value as int, rejecting booleans and non-integers.'''
    if isinstance(value, bool):
        raise ValueError(f'{label} must be a whole number')
    if isinstance(value, int):
        number = value
    elif isinstance(value, str):
        try:
            number = int(value.strip())
        except ValueError as exc:
            raise ValueError(f'{label} must be a whole number') from exc
    else:
        raise ValueError(f'{label} must be a whole number')
    if minimum is not None and number < minimum:
        raise ValueError(f'{label} must be at least {minimum}')
    return number


def check_price(value: Any, label: str = 'price') -> float:
    '''Return value as a finite, non-negative float.'''
    if isinstance(value, bool):
        raise ValueError(f'{label} must be a number')
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{label} must be a number') from exc
    if not math.isfinite(number) or number < 0:
        raise ValueError(f'{label} must be a non-negative number')
    return number


def remaining_days(arrival: date, shelf_days: int, today: date) -> int:
    '''Days left = arrival + shelf life - today.'''
    return (arrival + timedelta(days=shelf_days) - today).days


def take_flowers(conn: sqlite3.Connection, flower: str, quantity: int, today: date) -> float:
    '''Take quantity fresh flowers oldest-first and return their purchase cost.

    Must run inside a transaction. Raises ValueError before any change if fresh stock is short.
    '''
    if quantity <= 0:
        return 0.0
    rows = conn.execute(
        'SELECT id, quantity, unit_price, arrival, shelf_days FROM batches '
        'WHERE flower = ? AND quantity > 0 ORDER BY arrival, id',
        (flower,),
    ).fetchall()
    fresh: List[Tuple[int, int, float]] = []
    for batch_id, qty, unit_price, arrival, shelf_days in rows:
        if remaining_days(date.fromisoformat(arrival), int(shelf_days), today) > 0:
            fresh.append((int(batch_id), int(qty), float(unit_price)))
    available = sum(qty for _, qty, _ in fresh)
    if available < quantity:
        raise ValueError(f'not enough fresh {flower}: need {quantity}, have {available}')
    remaining = quantity
    cost = 0.0
    for batch_id, qty, unit_price in fresh:
        if remaining == 0:
            break
        used = min(qty, remaining)
        cost += used * unit_price
        conn.execute('UPDATE batches SET quantity = quantity - ? WHERE id = ?', (used, batch_id))
        remaining -= used
    return round(cost, 2)


class Stock:
    '''Flower batches with owner-entered shelf life, stored in the shared SQLite file.'''

    def __init__(self, path: Any, connection: Optional[sqlite3.Connection] = None) -> None:
        if connection is None:
            connection = open_connection(path)
        init_schema(connection)
        self._conn = connection

    def add_batch(self, flower: str, quantity: int, unit_price: float, arrival: DateLike, shelf_days: int) -> int:
        '''Store a new batch and return its id.'''
        name = check_name(flower, 'flower')
        count = check_int(quantity, 'quantity', 0)
        price = check_price(unit_price, 'unit price')
        arrival_day = to_date(arrival)
        shelf = check_int(shelf_days, 'shelf life days', 0)
        cursor = self._conn.execute(
            'INSERT INTO batches (flower, quantity, unit_price, arrival, shelf_days) VALUES (?, ?, ?, ?, ?)',
            (name, count, price, arrival_day.isoformat(), shelf),
        )
        return int(cursor.lastrowid)

    def days_left(self, today: DateLike) -> List[DayRow]:
        '''Return (flower, quantity, days_left, arrival) per batch with stock, soonest first.'''
        day = to_date(today)
        rows = self._conn.execute(
            'SELECT flower, quantity, arrival, shelf_days FROM batches WHERE quantity > 0 ORDER BY id'
        ).fetchall()
        result: List[DayRow] = []
        for flower, quantity, arrival, shelf_days in rows:
            arrival_day = date.fromisoformat(arrival)
            result.append((str(flower), int(quantity), remaining_days(arrival_day, int(shelf_days), day), arrival_day))
        result.sort(key=lambda row: (row[2], row[3]))
        return result

    def about_to_wilt(self, today: DateLike, within_days: int) -> List[DayRow]:
        '''Return batches whose days left are at most within_days.'''
        limit = check_int(within_days, 'within days')
        return [row for row in self.days_left(today) if row[2] <= limit]

    def use_flowers(self, flower: str, quantity: int, today: DateLike) -> float:
        '''Use quantity fresh flowers oldest-first; return their purchase cost.'''
        name = check_name(flower, 'flower')
        count = check_int(quantity, 'quantity', 0)
        day = to_date(today)
        with transaction(self._conn):
            return take_flowers(self._conn, name, count, day)
