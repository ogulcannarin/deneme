'''Parts stock: adding parts, listing them and using them on work orders.'''

import sqlite3

from auto_database import require_int, require_number, require_text
from auto_workorders import get_work_order


def add_part(conn: sqlite3.Connection, code: str, name: str, unit_price: float, quantity: int) -> None:
    part_code = require_text(code, 'part code')
    part_name = require_text(name, 'part name')
    price = require_number(unit_price, 'unit price')
    qty = require_int(quantity, 'quantity')
    if price < 0:
        raise ValueError('unit price must not be negative')
    if qty < 0:
        raise ValueError('quantity must not be negative')
    try:
        conn.execute(
            'INSERT INTO stock (code, name, unit_price, quantity) VALUES (?, ?, ?, ?)',
            (part_code, part_name, round(price, 2), qty),
        )
        conn.commit()
    except sqlite3.IntegrityError as exc:
        conn.rollback()
        raise ValueError(f'part {part_code} already exists') from exc


def list_stock(conn: sqlite3.Connection) -> list[tuple[str, str, float, int]]:
    rows = conn.execute('SELECT code, name, unit_price, quantity FROM stock ORDER BY code').fetchall()
    return [(str(r[0]), str(r[1]), float(r[2]), int(r[3])) for r in rows]


def use_part(conn: sqlite3.Connection, order_id: int, code: str, quantity: int) -> int:
    oid = require_int(order_id, 'order id')
    part_code = require_text(code, 'part code')
    qty = require_int(quantity, 'quantity')
    if qty <= 0:
        raise ValueError('quantity must be positive')
    order = get_work_order(conn, oid)
    if order['status'] == 'finished' and conn.execute(
        'SELECT 1 FROM invoices WHERE work_order_id = ?', (oid,)
    ).fetchone() is not None:
        raise ValueError(f'work order {oid} is already invoiced')
    try:
        row = conn.execute(
            'SELECT unit_price, quantity FROM stock WHERE code = ?', (part_code,)
        ).fetchone()
        if row is None:
            raise ValueError(f'part {part_code} is not in stock')
        unit_price = float(row[0])
        available = int(row[1])
        if qty > available:
            raise ValueError(
                f'only {available} of {part_code} in stock, {qty} requested'
            )
        cursor = conn.execute(
            'UPDATE stock SET quantity = quantity - ? WHERE code = ? AND quantity >= ?',
            (qty, part_code, qty),
        )
        if cursor.rowcount != 1:
            raise ValueError(f'only {available} of {part_code} in stock, {qty} requested')
        conn.execute(
            'INSERT INTO work_order_parts (work_order_id, code, quantity, unit_price) VALUES (?, ?, ?, ?)',
            (oid, part_code, qty, unit_price),
        )
        remaining_row = conn.execute('SELECT quantity FROM stock WHERE code = ?', (part_code,)).fetchone()
        remaining = int(remaining_row[0])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    return remaining
