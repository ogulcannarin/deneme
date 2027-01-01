'''Invoice issuing and lookup.'''

import sqlite3
from datetime import date
from typing import Any

from auto_database import require_int, require_number
from auto_workorders import get_work_order


def issue_invoice(
    conn: sqlite3.Connection,
    order_id: int,
    labour_hours: float,
    hourly_rate: float,
) -> dict[str, Any]:
    oid = require_int(order_id, 'order id')
    hours = require_number(labour_hours, 'labour hours')
    rate = require_number(hourly_rate, 'hourly rate')
    if hours < 0:
        raise ValueError('labour hours must not be negative')
    if rate < 0:
        raise ValueError('hourly rate must not be negative')
    order = get_work_order(conn, oid)
    if order['status'] != 'finished':
        raise ValueError(f'work order {oid} is not finished')
    if conn.execute('SELECT 1 FROM invoices WHERE work_order_id = ?', (oid,)).fetchone() is not None:
        raise ValueError(f'work order {oid} is already invoiced')
    rows = conn.execute(
        'SELECT code, SUM(quantity), unit_price FROM work_order_parts '
        'WHERE work_order_id = ? GROUP BY code, unit_price ORDER BY code',
        (oid,),
    ).fetchall()
    parts = [(str(r[0]), int(r[1]), round(float(r[2]), 2)) for r in rows]
    parts_total = round(sum(qty * price for _, qty, price in parts), 2)
    labour = round(hours * rate, 2)
    total = round(parts_total + labour, 2)
    today = date.today()
    try:
        cursor = conn.execute(
            'INSERT INTO invoices (work_order_id, issued_year, issued_month, labour_hours, '
            'hourly_rate, labour, parts_total, total) VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
            (oid, today.year, today.month, hours, rate, labour, parts_total, total),
        )
        number = int(cursor.lastrowid)
        conn.executemany(
            'INSERT INTO invoice_lines (invoice_id, code, quantity, unit_price) VALUES (?, ?, ?, ?)',
            [(number, code, qty, price) for code, qty, price in parts],
        )
        conn.commit()
    except sqlite3.IntegrityError as exc:
        conn.rollback()
        raise ValueError(f'work order {oid} is already invoiced') from exc
    except Exception:
        conn.rollback()
        raise
    return get_invoice(conn, number)


def get_invoice(conn: sqlite3.Connection, number: int) -> dict[str, Any]:
    num = require_int(number, 'invoice number')
    row = conn.execute(
        'SELECT work_order_id, labour_hours, hourly_rate, labour, parts_total, total, '
        'issued_year, issued_month FROM invoices WHERE id = ?',
        (num,),
    ).fetchone()
    if row is None:
        raise ValueError(f'invoice {num} does not exist')
    lines = conn.execute(
        'SELECT code, quantity, unit_price FROM invoice_lines WHERE invoice_id = ? ORDER BY id',
        (num,),
    ).fetchall()
    return {
        'number': num,
        'order_id': int(row[0]),
        'labour_hours': float(row[1]),
        'hourly_rate': float(row[2]),
        'labour': float(row[3]),
        'parts_total': float(row[4]),
        'total': float(row[5]),
        'issued_year': int(row[6]),
        'issued_month': int(row[7]),
        'parts': [(str(r[0]), int(r[1]), float(r[2])) for r in lines],
    }
