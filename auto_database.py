'''SQLite connection, schema and shared validation helpers.'''

import math
import sqlite3

SCHEMA = '''
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS vehicles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id INTEGER NOT NULL REFERENCES customers(id),
    plate TEXT NOT NULL,
    model TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS mechanics (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS work_orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id INTEGER NOT NULL REFERENCES vehicles(id),
    complaint TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('open', 'finished')),
    mechanic_id INTEGER REFERENCES mechanics(id)
);
CREATE TABLE IF NOT EXISTS stock (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    unit_price REAL NOT NULL CHECK (unit_price >= 0),
    quantity INTEGER NOT NULL CHECK (quantity >= 0)
);
CREATE TABLE IF NOT EXISTS work_order_parts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    work_order_id INTEGER NOT NULL REFERENCES work_orders(id),
    code TEXT NOT NULL REFERENCES stock(code),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    work_order_id INTEGER NOT NULL UNIQUE REFERENCES work_orders(id),
    issued_year INTEGER NOT NULL,
    issued_month INTEGER NOT NULL,
    labour_hours REAL NOT NULL,
    hourly_rate REAL NOT NULL,
    labour REAL NOT NULL,
    parts_total REAL NOT NULL,
    total REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS invoice_lines (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL REFERENCES invoices(id),
    code TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price REAL NOT NULL
);
'''


def connect(path: str) -> sqlite3.Connection:
    # Open or create the database file, enable foreign keys and ensure all tables exist.
    conn = sqlite3.connect(path)
    conn.execute('PRAGMA foreign_keys = ON')
    conn.executescript(SCHEMA)
    return conn


def require_text(value: object, field: str) -> str:
    text = '' if value is None else str(value).strip()
    if not text:
        raise ValueError(f'{field} must not be empty')
    return text


def require_int(value: object, field: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(f'{field} must be a whole number')
    return value


def require_number(value: object, field: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        raise ValueError(f'{field} must be a number')
    try:
        number = float(value)
    except ValueError as exc:
        raise ValueError(f'{field} must be a number') from exc
    if not math.isfinite(number):
        raise ValueError(f'{field} must be a finite number')
    return number
