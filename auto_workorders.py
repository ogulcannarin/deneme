'''Work orders: opening, assigning mechanics, finishing and reading.'''

import sqlite3
from typing import Any

from auto_database import require_int, require_text
from auto_mechanics import get_mechanic

STATUS_OPEN = 'open'
STATUS_FINISHED = 'finished'


def open_work_order(conn: sqlite3.Connection, vehicle_id: int, complaint: str) -> int:
    vid = require_int(vehicle_id, 'vehicle id')
    text = require_text(complaint, 'complaint')
    if conn.execute('SELECT 1 FROM vehicles WHERE id = ?', (vid,)).fetchone() is None:
        raise ValueError(f'vehicle {vid} does not exist')
    cursor = conn.execute(
        'INSERT INTO work_orders (vehicle_id, complaint, status) VALUES (?, ?, ?)',
        (vid, text, STATUS_OPEN),
    )
    conn.commit()
    return int(cursor.lastrowid)


def get_work_order(conn: sqlite3.Connection, order_id: int) -> dict[str, Any]:
    oid = require_int(order_id, 'order id')
    row = conn.execute(
        'SELECT id, vehicle_id, complaint, status, mechanic_id FROM work_orders WHERE id = ?',
        (oid,),
    ).fetchone()
    if row is None:
        raise ValueError(f'work order {oid} does not exist')
    mechanic_id = None if row[4] is None else int(row[4])
    return {
        'id': int(row[0]),
        'vehicle_id': int(row[1]),
        'complaint': str(row[2]),
        'status': str(row[3]),
        'mechanic_id': mechanic_id,
    }


def assign_mechanic(conn: sqlite3.Connection, order_id: int, mechanic_id: int) -> None:
    oid = require_int(order_id, 'order id')
    mid = require_int(mechanic_id, 'mechanic id')
    get_work_order(conn, oid)
    get_mechanic(conn, mid)
    conn.execute('UPDATE work_orders SET mechanic_id = ? WHERE id = ?', (mid, oid))
    conn.commit()


def finish_work_order(conn: sqlite3.Connection, order_id: int) -> None:
    oid = require_int(order_id, 'order id')
    get_work_order(conn, oid)
    conn.execute('UPDATE work_orders SET status = ? WHERE id = ?', (STATUS_FINISHED, oid))
    conn.commit()
