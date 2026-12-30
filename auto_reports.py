'''Monthly report over invoices issued in a given month.'''

import sqlite3
from typing import Any

from auto_database import require_int


def monthly_report(conn: sqlite3.Connection, year: int, month: int) -> dict[str, Any]:
    yr = require_int(year, 'year')
    mo = require_int(month, 'month')
    if mo < 1 or mo > 12:
        raise ValueError('month must be between 1 and 12')
    summary = conn.execute(
        'SELECT COUNT(*), COALESCE(SUM(total), 0.0) FROM invoices '
        'WHERE issued_year = ? AND issued_month = ?',
        (yr, mo),
    ).fetchone()
    part_rows = conn.execute(
        'SELECT l.code, SUM(l.quantity) FROM invoice_lines l '
        'JOIN invoices i ON i.id = l.invoice_id '
        'WHERE i.issued_year = ? AND i.issued_month = ? '
        'GROUP BY l.code ORDER BY l.code',
        (yr, mo),
    ).fetchall()
    return {
        'year': yr,
        'month': mo,
        'invoice_count': int(summary[0]),
        'total': round(float(summary[1]), 2),
        'parts_used': {str(r[0]): int(r[1]) for r in part_rows},
    }
