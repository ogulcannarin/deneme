"""SQLite-backed log of fuel refuels and average consumption."""

from __future__ import annotations

import math
import sqlite3

_SCHEMA = (
    "CREATE TABLE IF NOT EXISTS refuels ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
    "liters REAL NOT NULL, "
    "amount REAL NOT NULL, "
    "odometer REAL NOT NULL)"
)


def _finite_float(value: float | str, name: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(name + " must be a number") from exc
    if not math.isfinite(number):
        raise ValueError(name + " must be a finite number")
    return number


class FuelLog:
    """Stores refuels in a SQLite file so they survive restarts."""

    def __init__(self, path: str) -> None:
        self._conn = sqlite3.connect(path)
        self._conn.execute(_SCHEMA)
        self._conn.commit()

    def add_refuel(self, liters: float | str, amount: float | str, odometer: float | str) -> None:
        litres_value = _finite_float(liters, "liters")
        amount_value = _finite_float(amount, "amount")
        odometer_value = _finite_float(odometer, "odometer")
        self._conn.execute(
            "INSERT INTO refuels (liters, amount, odometer) VALUES (?, ?, ?)",
            (litres_value, amount_value, odometer_value),
        )
        self._conn.commit()

    def refuels(self) -> list[tuple[float, float, float]]:
        rows = self._conn.execute(
            "SELECT liters, amount, odometer FROM refuels ORDER BY id"
        ).fetchall()
        return [(float(row[0]), float(row[1]), float(row[2])) for row in rows]

    def average_consumption(self) -> float | None:
        rows = self.refuels()
        if len(rows) < 2:
            return None
        distance = rows[-1][2] - rows[0][2]
        if distance <= 0:
            return None
        litres = sum(row[0] for row in rows[1:])
        return litres * 100.0 / distance

    def close(self) -> None:
        self._conn.close()
