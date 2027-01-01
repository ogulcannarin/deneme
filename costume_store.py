'SQLite kalıcılık katmanı: kostüm, müşteri ve rezervasyon kayıtları.'

import sqlite3
from datetime import date, datetime
from typing import Any, Union

from rental_rules import overlaps, settle_return, validate_period

DEFAULT_DB = 'kostum.db'

SCHEMA = (
    'CREATE TABLE IF NOT EXISTS costumes ('
    'id INTEGER PRIMARY KEY AUTOINCREMENT, '
    'size, '
    'daily_fee REAL NOT NULL, '
    'deposit REAL NOT NULL, '
    'in_repair INTEGER NOT NULL DEFAULT 0)',
    'CREATE TABLE IF NOT EXISTS customers ('
    'id INTEGER PRIMARY KEY AUTOINCREMENT, '
    'name TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS reservations ('
    'id INTEGER PRIMARY KEY AUTOINCREMENT, '
    'costume_id INTEGER NOT NULL, '
    'customer_id INTEGER NOT NULL, '
    'first_day TEXT NOT NULL, '
    'last_day TEXT NOT NULL, '
    'handed_over INTEGER NOT NULL DEFAULT 0, '
    'returned INTEGER NOT NULL DEFAULT 0, '
    'return_day TEXT)',
)


def _money(value: Any, label: str) -> float:
    amount = float(value)
    if not amount >= 0:
        raise ValueError(label + ' negatif olamaz.')
    return round(amount, 2)


def _as_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value)
    raise TypeError('Tarih değeri bekleniyor.')


def _normalize_name(name: str) -> str:
    text = ' '.join(str(name).split())
    if not text:
        raise ValueError('Müşteri adı boş olamaz.')
    return text


class Store:
    'Kostüm kiralama verilerini tek bir SQLite dosyasında tutar.'

    def __init__(self, path: str = DEFAULT_DB) -> None:
        self._conn = sqlite3.connect(path)
        for statement in SCHEMA:
            self._conn.execute(statement)
        self._conn.commit()

    def close(self) -> None:
        self._conn.close()

    def _write(self, sql: str, params: tuple) -> int:
        cursor = self._conn.execute(sql, params)
        self._conn.commit()
        return int(cursor.lastrowid or 0)

    def _costume(self, costume_id: int) -> tuple:
        row = self._conn.execute(
            'SELECT id, size, daily_fee, deposit, in_repair FROM costumes WHERE id = ?',
            (costume_id,),
        ).fetchone()
        if row is None:
            raise KeyError('Kostüm bulunamadı: ' + str(costume_id))
        return tuple(row)

    def _customer_name(self, customer_id: int) -> str:
        row = self._conn.execute(
            'SELECT name FROM customers WHERE id = ?', (customer_id,)
        ).fetchone()
        if row is None:
            raise KeyError('Müşteri bulunamadı: ' + str(customer_id))
        return str(row[0])

    def _reservation(self, reservation_id: int) -> tuple:
        row = self._conn.execute(
            'SELECT id, costume_id, customer_id, first_day, last_day, handed_over, returned '
            'FROM reservations WHERE id = ?',
            (reservation_id,),
        ).fetchone()
        if row is None:
            raise KeyError('Rezervasyon bulunamadı: ' + str(reservation_id))
        return tuple(row)

    def _open_periods(self, costume_id: int) -> list:
        rows = self._conn.execute(
            'SELECT first_day, last_day FROM reservations WHERE costume_id = ? AND returned = 0',
            (costume_id,),
        ).fetchall()
        return [(date.fromisoformat(row[0]), date.fromisoformat(row[1])) for row in rows]

    def add_costume(self, size: Union[str, int], daily_fee: float, deposit: float) -> int:
        if isinstance(size, str):
            size = size.strip()
            if not size:
                raise ValueError('Beden boş olamaz.')
        fee = _money(daily_fee, 'Günlük ücret')
        dep = _money(deposit, 'Depozito')
        return self._write(
            'INSERT INTO costumes (size, daily_fee, deposit, in_repair) VALUES (?, ?, ?, 0)',
            (size, fee, dep),
        )

    def add_customer(self, name: str) -> int:
        return self._write('INSERT INTO customers (name) VALUES (?)', (_normalize_name(name),))

    def customer_name(self, customer_id: int) -> str:
        return self._customer_name(customer_id)

    def is_in_repair(self, costume_id: int) -> bool:
        return bool(self._costume(costume_id)[4])

    def send_to_repair(self, costume_id: int) -> None:
        self._costume(costume_id)
        self._conn.execute('UPDATE costumes SET in_repair = 1 WHERE id = ?', (costume_id,))
        self._conn.commit()

    def finish_repair(self, costume_id: int) -> None:
        self._costume(costume_id)
        self._conn.execute('UPDATE costumes SET in_repair = 0 WHERE id = ?', (costume_id,))
        self._conn.commit()

    def reserve(self, costume_id: int, customer_id: int, first_day: date, last_day: date) -> int:
        self._costume(costume_id)
        self._customer_name(customer_id)
        first = _as_date(first_day)
        last = _as_date(last_day)
        validate_period(first, last)
        if self.is_in_repair(costume_id):
            raise ValueError('Tamirdeki kostüm kiralanamaz.')
        for open_first, open_last in self._open_periods(costume_id):
            if overlaps(first, last, open_first, open_last):
                raise ValueError('Kostüm bu tarihler için zaten ayrılmış.')
        return self._write(
            'INSERT INTO reservations (costume_id, customer_id, first_day, last_day, handed_over, returned) '
            'VALUES (?, ?, ?, ?, 0, 0)',
            (costume_id, customer_id, first.isoformat(), last.isoformat()),
        )

    def reservation_info(self, reservation_id: int) -> dict:
        row = self._reservation(reservation_id)
        costume = self._costume(row[1])
        return {
            'reservation_id': int(row[0]),
            'costume_id': int(row[1]),
            'customer_id': int(row[2]),
            'customer_name': self._customer_name(row[2]),
            'size': costume[1],
            'first_day': date.fromisoformat(row[3]),
            'last_day': date.fromisoformat(row[4]),
            'handed_over': bool(row[5]),
            'returned': bool(row[6]),
        }

    def hand_over(self, reservation_id: int) -> None:
        row = self._reservation(reservation_id)
        if row[6]:
            raise ValueError('Bu rezervasyon zaten iade edildi.')
        if self.is_in_repair(row[1]):
            raise ValueError('Tamirdeki kostüm teslim edilemez.')
        self._conn.execute('UPDATE reservations SET handed_over = 1 WHERE id = ?', (reservation_id,))
        self._conn.commit()

    def return_costume(
        self,
        reservation_id: int,
        return_day: date,
        damaged: bool = False,
        repair_fee: float = 0.0,
    ) -> dict:
        repair = _money(repair_fee, 'Onarım ücreti')
        returned_on = _as_date(return_day)
        row = self._reservation(reservation_id)
        if row[6]:
            raise ValueError('Bu rezervasyon zaten iade edildi.')
        costume = self._costume(row[1])
        settlement = settle_return(
            float(costume[2]),
            float(costume[3]),
            date.fromisoformat(row[4]),
            returned_on,
            bool(damaged),
            repair,
        )
        self._conn.execute(
            'UPDATE reservations SET returned = 1, return_day = ? WHERE id = ?',
            (returned_on.isoformat(), reservation_id),
        )
        self._conn.commit()
        return settlement

    def due_on(self, day: date) -> list:
        text = _as_date(day).isoformat()
        rows = self._conn.execute(
            'SELECT r.id, r.costume_id, c.name, r.last_day FROM reservations r '
            'JOIN customers c ON c.id = r.customer_id '
            'WHERE r.last_day = ? AND r.returned = 0 ORDER BY r.id',
            (text,),
        ).fetchall()
        return [(int(row[0]), int(row[1]), str(row[2]), date.fromisoformat(row[3])) for row in rows]

    def open_reservations(self, costume_id: int) -> list:
        self._costume(costume_id)
        rows = self._conn.execute(
            'SELECT id, customer_id, first_day, last_day FROM reservations '
            'WHERE costume_id = ? AND returned = 0 ORDER BY id',
            (costume_id,),
        ).fetchall()
        return [
            (
                int(row[0]),
                self._customer_name(row[1]),
                date.fromisoformat(row[2]),
                date.fromisoformat(row[3]),
            )
            for row in rows
        ]

    def list_costumes(self) -> list:
        rows = self._conn.execute(
            'SELECT c.id, c.size, c.daily_fee, c.deposit, c.in_repair, '
            'EXISTS (SELECT 1 FROM reservations r WHERE r.costume_id = c.id '
            'AND r.handed_over = 1 AND r.returned = 0) '
            'FROM costumes c ORDER BY c.id'
        ).fetchall()
        return [
            (int(row[0]), row[1], float(row[2]), float(row[3]), bool(row[4]), bool(row[5]))
            for row in rows
        ]
