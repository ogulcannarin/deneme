'''Customer records.'''

import sqlite3
from typing import Any

from auto_database import require_int, require_text


def add_customer(conn: sqlite3.Connection, name: str, phone: str) -> int:
    clean_name = require_text(name, 'name')
    clean_phone = require_text(phone, 'phone')
    cursor = conn.execute(
        'INSERT INTO customers (name, phone) VALUES (?, ?)',
        (clean_name, clean_phone),
    )
    conn.commit()
    return int(cursor.lastrowid)


def get_customer(conn: sqlite3.Connection, customer_id: int) -> dict[str, Any]:
    cid = require_int(customer_id, 'customer id')
    row = conn.execute(
        'SELECT id, name, phone FROM customers WHERE id = ?', (cid,)
    ).fetchone()
    if row is None:
        raise ValueError(f'customer {cid} does not exist')
    return {'id': int(row[0]), 'name': str(row[1]), 'phone': str(row[2])}
