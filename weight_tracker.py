'''SQLite-backed body weight tracking with BMI and change calculations.'''

import math
import re
import sqlite3
from datetime import date

_DATE_PATTERN = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')
_HEIGHT_KEY = 'height_m'


def _positive_number(value: object, name: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f'{name} bir sayı olmalı.')
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{name} geçerli bir sayı olmalı.') from exc
    if not math.isfinite(number) or number <= 0:
        raise ValueError(f'{name} pozitif bir sayı olmalı.')
    return number


def _validate_day(value: object) -> str:
    if not isinstance(value, str) or _DATE_PATTERN.fullmatch(value) is None:
        raise ValueError('Tarih YYYY-MM-DD biçiminde olmalı.')
    try:
        date.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f'Geçersiz tarih: {value}') from exc
    return value


def bmi(weight_kg: float, height_m: float) -> float:
    '''Return the body mass index for a weight in kg and a height in metres.'''
    weight = _positive_number(weight_kg, 'Kilo')
    height = _positive_number(height_m, 'Boy')
    return weight / (height * height)


class WeightTracker:
    '''Stores dated weights and a height in a SQLite file at the given path.'''

    def __init__(self, path: str) -> None:
        self._conn = sqlite3.connect(str(path))
        self._conn.execute(
            'CREATE TABLE IF NOT EXISTS weights '
            '(day TEXT PRIMARY KEY, weight_kg REAL NOT NULL)'
        )
        self._conn.execute(
            'CREATE TABLE IF NOT EXISTS settings '
            '(key TEXT PRIMARY KEY, value REAL NOT NULL)'
        )
        self._conn.commit()

    def add(self, day: str, weight_kg: float) -> None:
        '''Record a weight for a YYYY-MM-DD date.'''
        checked_day = _validate_day(day)
        weight = _positive_number(weight_kg, 'Kilo')
        self._conn.execute(
            'INSERT OR REPLACE INTO weights (day, weight_kg) VALUES (?, ?)',
            (checked_day, weight),
        )
        self._conn.commit()

    def set_height(self, height_m: float) -> None:
        '''Store the height in metres.'''
        height = _positive_number(height_m, 'Boy')
        self._conn.execute(
            'INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)',
            (_HEIGHT_KEY, height),
        )
        self._conn.commit()

    def entries(self) -> list[tuple[str, float]]:
        '''Return (date, weight_kg) tuples sorted by date, oldest first.'''
        rows = self._conn.execute(
            'SELECT day, weight_kg FROM weights ORDER BY day ASC'
        ).fetchall()
        return [(str(day), float(weight)) for day, weight in rows]

    def _height(self) -> float | None:
        row = self._conn.execute(
            'SELECT value FROM settings WHERE key = ?', (_HEIGHT_KEY,)
        ).fetchone()
        if row is None:
            return None
        return float(row[0])

    def bmi(self) -> float:
        '''Return the BMI computed from the latest weight by date.'''
        entries = self.entries()
        if not entries:
            raise ValueError('Henüz kilo kaydı yok.')
        height = self._height()
        if height is None:
            raise ValueError('Önce boy girilmeli.')
        return bmi(entries[-1][1], height)

    def change_since_start(self) -> float:
        '''Return latest weight minus first weight by date, in kg.'''
        entries = self.entries()
        if not entries:
            raise ValueError('Henüz kilo kaydı yok.')
        return entries[-1][1] - entries[0][1]

    def close(self) -> None:
        '''Close the underlying database connection.'''
        self._conn.close()

    def __enter__(self) -> 'WeightTracker':
        return self

    def __exit__(self, exc_type: object, exc: object, tb: object) -> None:
        self.close()
