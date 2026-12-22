'''Framework-independent domain service for small library lending.

All business rules live here. The HTTP layer only maps calls and errors.
Persistence uses the sqlite3 standard module. Every mutating operation runs
inside a BEGIN IMMEDIATE transaction, so copy accounting cannot oversell and
the 3-loan limit cannot be bypassed by concurrent requests.
'''

import os
import sqlite3
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Iterator, List, Optional, Tuple, Union

LOAN_PERIOD_DAYS = 14
MAX_ACTIVE_LOANS = 3
DEFAULT_FINE_PER_DAY = Decimal('1.00')
CENT = Decimal('0.01')
STATUS_ACTIVE = 'active'
STATUS_RETURNED = 'returned'

_SCHEMA = '''
CREATE TABLE IF NOT EXISTS books (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT NOT NULL,
    isbn TEXT NOT NULL,
    copies INTEGER NOT NULL CHECK (copies >= 0),
    available INTEGER NOT NULL CHECK (available >= 0 AND available <= copies)
);
CREATE TABLE IF NOT EXISTS members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS loans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER NOT NULL,
    member_id INTEGER NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'returned')),
    loan_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    return_date TEXT,
    days_overdue INTEGER,
    fine TEXT
);
CREATE INDEX IF NOT EXISTS idx_loans_book ON loans(book_id);
CREATE INDEX IF NOT EXISTS idx_loans_member ON loans(member_id);
'''


@dataclass
class Book:
    '''A catalogue entry with total and currently available copies.'''

    id: int
    title: str
    author: str
    isbn: str
    copies: int
    available: int


@dataclass
class Member:
    '''A registered library member.'''

    id: int
    name: str


@dataclass
class Loan:
    '''A loan record, active or returned.'''

    id: int
    book_id: int
    member_id: int
    status: str
    loan_date: date
    due_date: date
    return_date: Optional[date]
    days_overdue: Optional[int]
    fine: Optional[Decimal]


def _clean_text(value: Any, field: str) -> str:
    '''Return the stripped text or raise ValueError when empty or not a string.'''
    if not isinstance(value, str):
        raise ValueError(f'{field} must be a string')
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f'{field} must not be empty')
    return cleaned


def _check_copies(copies: Any) -> int:
    '''Validate a copy count: a non-negative integer, bool excluded.'''
    if isinstance(copies, bool) or not isinstance(copies, int):
        raise ValueError('copies must be an integer')
    if copies < 0:
        raise ValueError('copies must not be negative')
    return copies


def _check_date(value: Any, field: str) -> date:
    '''Validate a calendar date, normalising datetimes to their date part.'''
    if isinstance(value, datetime):
        return value.date()
    if not isinstance(value, date):
        raise ValueError(f'{field} must be a date')
    return value


def _check_fine_rate(value: Any) -> Decimal:
    '''Validate the per-day fine rate: a finite, non-negative number.'''
    if isinstance(value, bool):
        raise ValueError('fine_per_day must be a number')
    try:
        rate = value if isinstance(value, Decimal) else Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise ValueError('fine_per_day must be a number') from exc
    if not rate.is_finite() or rate < 0:
        raise ValueError('fine_per_day must be a finite non-negative number')
    return rate


def _is_memory_path(path: str) -> bool:
    '''Return True when path names a private in-memory SQLite database.'''
    if path == ':memory:' or path == '':
        return True
    if path.startswith('file:') and ('mode=memory' in path or ':memory:' in path):
        return True
    return False


def _book_row(conn: sqlite3.Connection, book_id: int) -> sqlite3.Row:
    '''Fetch a book row or raise KeyError when it does not exist.'''
    row = conn.execute('SELECT * FROM books WHERE id = ?', (book_id,)).fetchone()
    if row is None:
        raise KeyError(f'book {book_id} not found')
    return row


def _member_row(conn: sqlite3.Connection, member_id: int) -> sqlite3.Row:
    '''Fetch a member row or raise KeyError when it does not exist.'''
    row = conn.execute('SELECT * FROM members WHERE id = ?', (member_id,)).fetchone()
    if row is None:
        raise KeyError(f'member {member_id} not found')
    return row


def _loan_row(conn: sqlite3.Connection, loan_id: int) -> sqlite3.Row:
    '''Fetch a loan row or raise KeyError when it does not exist.'''
    row = conn.execute('SELECT * FROM loans WHERE id = ?', (loan_id,)).fetchone()
    if row is None:
        raise KeyError(f'loan {loan_id} not found')
    return row


def _row_to_book(row: sqlite3.Row) -> Book:
    '''Convert a books row into a Book.'''
    return Book(
        id=int(row['id']),
        title=str(row['title']),
        author=str(row['author']),
        isbn=str(row['isbn']),
        copies=int(row['copies']),
        available=int(row['available']),
    )


def _row_to_member(row: sqlite3.Row) -> Member:
    '''Convert a members row into a Member.'''
    return Member(id=int(row['id']), name=str(row['name']))


def _row_to_loan(row: sqlite3.Row) -> Loan:
    '''Convert a loans row into a Loan, decoding dates and Decimal fines.'''
    return_raw = row['return_date']
    days_raw = row['days_overdue']
    fine_raw = row['fine']
    return Loan(
        id=int(row['id']),
        book_id=int(row['book_id']),
        member_id=int(row['member_id']),
        status=str(row['status']),
        loan_date=date.fromisoformat(str(row['loan_date'])),
        due_date=date.fromisoformat(str(row['due_date'])),
        return_date=date.fromisoformat(str(return_raw)) if return_raw is not None else None,
        days_overdue=int(days_raw) if days_raw is not None else None,
        fine=Decimal(str(fine_raw)) if fine_raw is not None else None,
    )


class LibraryService:
    '''Business operations for books, members and loans.

    Raises KeyError for unknown identifiers, ValueError for invalid input and
    RuntimeError for business conflicts such as no free copy or active loans.
    '''

    def __init__(
        self,
        db_path: Union[str, os.PathLike],
        fine_per_day: Decimal = DEFAULT_FINE_PER_DAY,
    ) -> None:
        '''Open (and create if needed) the SQLite database at db_path.

        In-memory paths keep one shared connection for the service lifetime,
        because each new connection to ':memory:' is an empty database.
        File paths open a short-lived connection per operation.
        '''
        self._db_path = os.fspath(db_path)
        self._fine_per_day = _check_fine_rate(fine_per_day)
        self._shared: Optional[sqlite3.Connection] = None
        if _is_memory_path(self._db_path):
            shared = self._open()
            shared.executescript(_SCHEMA)
            self._shared = shared
        else:
            conn = self._connect()
            try:
                conn.executescript(_SCHEMA)
            finally:
                conn.close()

    @property
    def fine_per_day(self) -> Decimal:
        '''The configured fine per overdue day.'''
        return self._fine_per_day

    def _open(self) -> sqlite3.Connection:
        '''Open a fresh connection in autocommit mode with a lock timeout.'''
        uri = self._db_path.startswith('file:')
        conn = sqlite3.connect(
            self._db_path,
            timeout=30.0,
            isolation_level=None,
            check_same_thread=False,
            uri=uri,
        )
        conn.row_factory = sqlite3.Row
        return conn

    def _connect(self) -> sqlite3.Connection:
        '''Return the shared in-memory connection, or open a new one for files.'''
        if self._shared is not None:
            return self._shared
        return self._open()

    @contextmanager
    def _reader(self) -> Iterator[sqlite3.Connection]:
        '''Yield a connection for read-only use; close it unless it is shared.'''
        conn = self._connect()
        try:
            yield conn
        finally:
            if conn is not self._shared:
                conn.close()

    @contextmanager
    def _transaction(self) -> Iterator[sqlite3.Connection]:
        '''Yield a connection inside BEGIN IMMEDIATE; commit or roll back.'''
        conn = self._connect()
        try:
            conn.execute('BEGIN IMMEDIATE')
            yield conn
            conn.execute('COMMIT')
        except BaseException:
            if conn.in_transaction:
                conn.execute('ROLLBACK')
            raise
        finally:
            if conn is not self._shared:
                conn.close()

    # ------------------------------------------------------------------ books

    def add_book(self, title: str, author: str, isbn: str, copies: int) -> Book:
        '''Add a book with the given number of copies, all initially available.'''
        clean_title = _clean_text(title, 'title')
        clean_author = _clean_text(author, 'author')
        clean_isbn = _clean_text(isbn, 'isbn')
        count = _check_copies(copies)
        with self._transaction() as conn:
            cur = conn.execute(
                'INSERT INTO books (title, author, isbn, copies, available) VALUES (?, ?, ?, ?, ?)',
                (clean_title, clean_author, clean_isbn, count, count),
            )
            book_id = int(cur.lastrowid or 0)
        return self.get_book(book_id)

    def get_book(self, book_id: int) -> Book:
        '''Return the book with book_id or raise KeyError.'''
        with self._reader() as conn:
            return _row_to_book(_book_row(conn, book_id))

    def list_books(self) -> List[Book]:
        '''Return all books ordered by id.'''
        with self._reader() as conn:
            rows = conn.execute('SELECT * FROM books ORDER BY id').fetchall()
            return [_row_to_book(row) for row in rows]

    def search_books(self, query: str) -> List[Book]:
        '''Return books whose title or author contains query, case-insensitively.

        Matching uses str.casefold on both sides, so Turkish dotted and dotless
        letters are folded as Python defines them.
        '''
        if not isinstance(query, str):
            raise ValueError('query must be a string')
        needle = query.casefold()
        return [
            book
            for book in self.list_books()
            if needle in book.title.casefold() or needle in book.author.casefold()
        ]

    def update_book(
        self,
        book_id: int,
        title: str,
        author: str,
        isbn: str,
        copies: int,
    ) -> Book:
        '''Update book fields. Refuse (RuntimeError) if copies is below the loaned count.'''
        clean_title = _clean_text(title, 'title')
        clean_author = _clean_text(author, 'author')
        clean_isbn = _clean_text(isbn, 'isbn')
        count = _check_copies(copies)
        with self._transaction() as conn:
            _book_row(conn, book_id)
            on_loan = int(
                conn.execute(
                    'SELECT COUNT(*) FROM loans WHERE book_id = ? AND status = ?',
                    (book_id, STATUS_ACTIVE),
                ).fetchone()[0]
            )
            if count < on_loan:
                raise RuntimeError(
                    f'cannot set copies to {count}: {on_loan} copies are on loan',
                )
            conn.execute(
                'UPDATE books SET title = ?, author = ?, isbn = ?, copies = ?, available = ? WHERE id = ?',
                (clean_title, clean_author, clean_isbn, count, count - on_loan, book_id),
            )
        return self.get_book(book_id)

    def delete_book(self, book_id: int) -> None:
        '''Delete a book. Refuse (RuntimeError) while any loan is still active.

        Returned loans remain in the loan history table.
        '''
        with self._transaction() as conn:
            _book_row(conn, book_id)
            on_loan = int(
                conn.execute(
                    'SELECT COUNT(*) FROM loans WHERE book_id = ? AND status = ?',
                    (book_id, STATUS_ACTIVE),
                ).fetchone()[0]
            )
            if on_loan > 0:
                raise RuntimeError(f'book {book_id} has {on_loan} active loan(s)')
            conn.execute('DELETE FROM books WHERE id = ?', (book_id,))

    # ---------------------------------------------------------------- members

    def register_member(self, name: str) -> Member:
        '''Register a member with a non-blank name.'''
        clean_name = _clean_text(name, 'name')
        with self._transaction() as conn:
            cur = conn.execute('INSERT INTO members (name) VALUES (?)', (clean_name,))
            member_id = int(cur.lastrowid or 0)
        return self.get_member(member_id)

    def get_member(self, member_id: int) -> Member:
        '''Return the member with member_id or raise KeyError.'''
        with self._reader() as conn:
            return _row_to_member(_member_row(conn, member_id))

    # ------------------------------------------------------------------ loans

    def borrow(self, member_id: int, book_id: int, loan_date: date) -> Loan:
        '''Lend a copy of book_id to member_id starting on loan_date.

        Checks run in order: member exists, book exists, member below the
        active-loan limit, and at least one available copy. The due date is
        loan_date plus LOAN_PERIOD_DAYS.
        '''
        start = _check_date(loan_date, 'loan_date')
        due = start + timedelta(days=LOAN_PERIOD_DAYS)
        with self._transaction() as conn:
            _member_row(conn, member_id)
            book = _book_row(conn, book_id)
            active = int(
                conn.execute(
                    'SELECT COUNT(*) FROM loans WHERE member_id = ? AND status = ?',
                    (member_id, STATUS_ACTIVE),
                ).fetchone()[0]
            )
            if active >= MAX_ACTIVE_LOANS:
                raise RuntimeError(
                    f'member {member_id} already has {MAX_ACTIVE_LOANS} active loans',
                )
            if int(book['available']) <= 0:
                raise RuntimeError(f'no available copies of book {book_id}')
            updated = conn.execute(
                'UPDATE books SET available = available - 1 WHERE id = ? AND available > 0',
                (book_id,),
            )
            if updated.rowcount != 1:
                raise RuntimeError(f'no available copies of book {book_id}')
            cur = conn.execute(
                'INSERT INTO loans (book_id, member_id, status, loan_date, due_date, '
                'return_date, days_overdue, fine) VALUES (?, ?, ?, ?, ?, NULL, NULL, NULL)',
                (book_id, member_id, STATUS_ACTIVE, start.isoformat(), due.isoformat()),
            )
            loan_id = int(cur.lastrowid or 0)
        return Loan(
            id=loan_id,
            book_id=book_id,
            member_id=member_id,
            status=STATUS_ACTIVE,
            loan_date=start,
            due_date=due,
            return_date=None,
            days_overdue=None,
            fine=None,
        )

    def return_loan(self, loan_id: int, return_date: date) -> Loan:
        '''Return a loan on return_date, recording overdue days and fine.

        Overdue days are whole calendar days after the due date. The fine is
        overdue days times fine_per_day, quantized to cents with ROUND_HALF_UP.
        '''
        returned_on = _check_date(return_date, 'return_date')
        with self._transaction() as conn:
            row = _loan_row(conn, loan_id)
            if str(row['status']) != STATUS_ACTIVE:
                raise RuntimeError(f'loan {loan_id} is already returned')
            loaned_on = date.fromisoformat(str(row['loan_date']))
            if returned_on < loaned_on:
                raise ValueError('return_date must not be before loan_date')
            due = date.fromisoformat(str(row['due_date']))
            overdue = max(0, (returned_on - due).days)
            fine = (self._fine_per_day * overdue).quantize(CENT, rounding=ROUND_HALF_UP)
            conn.execute(
                'UPDATE loans SET status = ?, return_date = ?, days_overdue = ?, fine = ? WHERE id = ?',
                (STATUS_RETURNED, returned_on.isoformat(), overdue, str(fine), loan_id),
            )
            conn.execute(
                'UPDATE books SET available = available + 1 WHERE id = ?',
                (int(row['book_id']),),
            )
        with self._reader() as reader:
            return _row_to_loan(_loan_row(reader, loan_id))

    def renew_loan(self, loan_id: int, renew_date: date) -> Loan:
        '''Extend an active loan's due date by LOAN_PERIOD_DAYS.

        Checks run in order: loan exists (KeyError), loan not returned
        (RuntimeError), renew_date not before loan_date (ValueError), and
        renew_date not after the current due date (RuntimeError). Renewal on
        the due date itself is allowed, and a loan may be renewed repeatedly.
        Status and copy availability are not changed.
        '''
        renewed_on = _check_date(renew_date, 'renew_date')
        with self._transaction() as conn:
            row = _loan_row(conn, loan_id)
            if str(row['status']) != STATUS_ACTIVE:
                raise RuntimeError(f'loan {loan_id} is already returned')
            loaned_on = date.fromisoformat(str(row['loan_date']))
            if renewed_on < loaned_on:
                raise ValueError('renew_date must not be before loan_date')
            due = date.fromisoformat(str(row['due_date']))
            if renewed_on > due:
                raise RuntimeError(f'loan {loan_id} is overdue and cannot be renewed')
            new_due = due + timedelta(days=LOAN_PERIOD_DAYS)
            conn.execute(
                'UPDATE loans SET due_date = ? WHERE id = ?',
                (new_due.isoformat(), loan_id),
            )
        with self._reader() as reader:
            return _row_to_loan(_loan_row(reader, loan_id))

    def loans_for_book(self, book_id: int) -> List[Loan]:
        '''Return all loans of a book, returned and active, in borrow order.'''
        with self._reader() as conn:
            _book_row(conn, book_id)
            rows = conn.execute(
                'SELECT * FROM loans WHERE book_id = ? ORDER BY id',
                (book_id,),
            ).fetchall()
            return [_row_to_loan(row) for row in rows]

    def loans_for_member(self, member_id: int) -> List[Loan]:
        '''Return all loans of a member, returned and active, in borrow order.'''
        with self._reader() as conn:
            _member_row(conn, member_id)
            rows = conn.execute(
                'SELECT * FROM loans WHERE member_id = ? ORDER BY id',
                (member_id,),
            ).fetchall()
            return [_row_to_loan(row) for row in rows]

    def overdue_loans(self, as_of: date) -> List[Loan]:
        '''Return active loans whose due date is strictly before as_of.

        Ordered by due date ascending, then loan id ascending. Read-only.
        '''
        day = _check_date(as_of, 'as_of')
        with self._reader() as conn:
            rows = conn.execute(
                'SELECT * FROM loans WHERE status = ? AND due_date < ? ORDER BY due_date ASC, id ASC',
                (STATUS_ACTIVE, day.isoformat()),
            ).fetchall()
            return [_row_to_loan(row) for row in rows]

    def popular_books(self, limit: int = 5) -> List[Tuple[Book, int]]:
        '''Return up to limit (book, loan count) pairs, most borrowed first.

        Counts returned and active loans. Books never loaned are excluded.
        Ties are ordered by book id ascending. Read-only.
        '''
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 1:
            raise ValueError('limit must be a positive integer')
        with self._reader() as conn:
            rows = conn.execute(
                'SELECT b.id, b.title, b.author, b.isbn, b.copies, b.available, '
                'COUNT(l.id) AS loan_count FROM books AS b '
                'JOIN loans AS l ON l.book_id = b.id '
                'GROUP BY b.id ORDER BY loan_count DESC, b.id ASC LIMIT ?',
                (limit,),
            ).fetchall()
            return [(_row_to_book(row), int(row['loan_count'])) for row in rows]
