"""SQLite-backed log of study sessions with weekly per-course totals."""
import math
import sqlite3
from datetime import date, datetime, timedelta
from typing import Optional, Union

DayInput = Optional[Union[date, str]]


def _to_date(day: DayInput) -> date:
    if day is None:
        return date.today()
    if isinstance(day, datetime):
        return day.date()
    if isinstance(day, date):
        return day
    if isinstance(day, str):
        try:
            return date.fromisoformat(day.strip())
        except ValueError:
            raise ValueError('day must be an ISO date (YYYY-MM-DD)') from None
    raise ValueError('day must be a date or an ISO date string')


class StudyLog:
    def __init__(self, db_path: str) -> None:
        self._conn = sqlite3.connect(db_path)
        self._conn.execute(
            'CREATE TABLE IF NOT EXISTS sessions ('
            'id INTEGER PRIMARY KEY AUTOINCREMENT, '
            'course TEXT NOT NULL, '
            'hours REAL NOT NULL, '
            'day TEXT NOT NULL)'
        )
        self._conn.commit()

    def add_session(self, course: str, hours: float, day: DayInput = None) -> None:
        if not isinstance(course, str) or not course.strip():
            raise ValueError('course must be a non-empty name')
        if isinstance(hours, bool) or not isinstance(hours, (int, float)):
            raise ValueError('hours must be a number')
        value = float(hours)
        if not math.isfinite(value) or value <= 0:
            raise ValueError('hours must be a positive number')
        session_day = _to_date(day)
        self._conn.execute(
            'INSERT INTO sessions (course, hours, day) VALUES (?, ?, ?)',
            (course.strip(), value, session_day.isoformat()),
        )
        self._conn.commit()

    def weekly_report(self) -> dict[date, dict[str, float]]:
        rows = self._conn.execute(
            'SELECT course, hours, day FROM sessions ORDER BY id'
        ).fetchall()
        report: dict[date, dict[str, float]] = {}
        for course, hours, day_text in rows:
            session_day = date.fromisoformat(day_text)
            monday = session_day - timedelta(days=session_day.weekday())
            totals = report.setdefault(monday, {})
            totals[course] = totals.get(course, 0.0) + float(hours)
        return report

    def close(self) -> None:
        self._conn.close()
