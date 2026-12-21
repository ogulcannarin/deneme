import sqlite3
from datetime import datetime, timedelta, timezone
from typing import Any, Optional

_SCHEMA = '''
CREATE TABLE IF NOT EXISTS plants (
    name TEXT PRIMARY KEY,
    interval_days INTEGER NOT NULL CHECK (interval_days >= 1),
    last_watered TEXT
)
'''


def _clean_name(name: Any) -> str:
    if not isinstance(name, str):
        raise TypeError('bitki adı metin olmalı')
    return name.strip()


def _comparable(value: datetime) -> datetime:
    # Convert aware datetimes to naive UTC so that all arithmetic uses one form.
    if value.tzinfo is not None and value.utcoffset() is not None:
        return value.astimezone(timezone.utc).replace(tzinfo=None)
    return value


class Tracker:
    def __init__(self, path: str) -> None:
        self._conn: sqlite3.Connection = sqlite3.connect(path)
        with self._conn:
            self._conn.execute(_SCHEMA)

    def close(self) -> None:
        self._conn.close()

    def add_plant(self, name: str, interval_days: int) -> None:
        clean = _clean_name(name)
        if not clean:
            raise ValueError('bitki adı boş olamaz')
        if isinstance(interval_days, bool) or not isinstance(interval_days, int):
            raise TypeError('interval_days tam sayı olmalı')
        if interval_days < 1:
            raise ValueError('interval_days en az 1 olmalı')
        try:
            with self._conn:
                self._conn.execute(
                    'INSERT INTO plants (name, interval_days, last_watered) VALUES (?, ?, NULL)',
                    (clean, interval_days),
                )
        except sqlite3.IntegrityError as exc:
            raise ValueError(f'{clean} zaten ekli') from exc

    def water(self, name: str, when: datetime) -> None:
        clean = _clean_name(name)
        if not isinstance(when, datetime):
            raise TypeError('sulama zamanı datetime olmalı')
        with self._conn:
            cursor = self._conn.execute(
                'UPDATE plants SET last_watered = ? WHERE name = ?',
                (when.isoformat(), clean),
            )
        if cursor.rowcount == 0:
            raise KeyError(clean)

    def last_watered(self, name: str) -> Optional[datetime]:
        clean = _clean_name(name)
        row = self._conn.execute(
            'SELECT last_watered FROM plants WHERE name = ?', (clean,)
        ).fetchone()
        if row is None:
            raise KeyError(clean)
        if row[0] is None:
            return None
        return datetime.fromisoformat(row[0])

    def due(self, now: datetime) -> list[str]:
        if not isinstance(now, datetime):
            raise TypeError('now datetime olmalı')
        current = _comparable(now)
        rows = self._conn.execute(
            'SELECT name, interval_days, last_watered FROM plants'
        ).fetchall()
        result: list[str] = []
        for name, interval_days, watered in rows:
            if watered is None:
                result.append(name)
                continue
            elapsed = current - _comparable(datetime.fromisoformat(watered))
            if elapsed >= timedelta(days=interval_days):
                result.append(name)
        return sorted(result)
