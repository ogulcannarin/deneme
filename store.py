"""Store facade for the driving school program.

The sections live in their own modules: candidates and instructor/vehicle
records in store_core.py, lessons in store_lessons.py, exams in
store_exams.py and installments in store_installments.py. Store combines
them over one SQLite connection, so every section shares the same file.
"""

import sqlite3

from store_core import (
    SCHEMA,
    BaseRecords,
    CandidateMixin,
    FleetMixin,
    add_months,
    parse_when,
)
from store_exams import ExamMixin
from store_installments import InstallmentMixin
from store_lessons import LessonMixin

__all__ = ['Store', 'parse_when', 'add_months']


class Store(
    CandidateMixin,
    FleetMixin,
    LessonMixin,
    ExamMixin,
    InstallmentMixin,
    BaseRecords,
):
    '''Persistent driving school records kept in a SQLite file.'''

    def __init__(self, path: str) -> None:
        '''Open or create the SQLite file at path and create missing tables.'''
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.execute('PRAGMA foreign_keys = ON')
        with self._conn:
            for statement in SCHEMA:
                self._conn.execute(statement)

    def close(self) -> None:
        '''Close the database connection.'''
        self._conn.close()
