'''Mechanic records.'''

import sqlite3
from typing import Any

from auto_database import require_int, require_text


def add_mechanic(conn: sqlite3.Connection, name: str) -> int:
    clean_name = require_text(name, 'name')
    cursor = conn.execute('INSERT INTO mechanics (name) VALUES (?)', (clean_name,))
    conn.commit()
    return int(cursor.lastrowid)


def get_mechanic(conn: sqlite3.Connection, mechanic_id: int) -> dict[str, Any]:
    mid = require_int(mechanic_id, 'mechanic id')
    row = conn.execute('SELECT id, name FROM mechanics WHERE id = ?', (mid,)).fetchone()
    if row is None:
        raise ValueError(f'mechanic {mid} does not exist')
    return {'id': int(row[0]), 'name': str(row[1])}
