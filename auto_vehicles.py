'''Vehicle records linked to customers.'''

import sqlite3
from typing import Any

from auto_customers import get_customer
from auto_database import require_int, require_text


def add_vehicle(conn: sqlite3.Connection, customer_id: int, plate: str, model: str) -> int:
    cid = require_int(customer_id, 'customer id')
    clean_plate = require_text(plate, 'plate')
    clean_model = require_text(model, 'model')
    get_customer(conn, cid)
    cursor = conn.execute(
        'INSERT INTO vehicles (customer_id, plate, model) VALUES (?, ?, ?)',
        (cid, clean_plate, clean_model),
    )
    conn.commit()
    return int(cursor.lastrowid)


def get_vehicle(conn: sqlite3.Connection, vehicle_id: int) -> dict[str, Any]:
    vid = require_int(vehicle_id, 'vehicle id')
    row = conn.execute(
        'SELECT id, customer_id, plate, model FROM vehicles WHERE id = ?', (vid,)
    ).fetchone()
    if row is None:
        raise ValueError(f'vehicle {vid} does not exist')
    return {
        'id': int(row[0]),
        'customer_id': int(row[1]),
        'plate': str(row[2]),
        'model': str(row[3]),
    }
