'''FastAPI HTTP layer for the library lending service.

Routes only translate HTTP to LibraryService calls. Every business exception
is mapped to a status code in one place: KeyError to 404, RuntimeError to 409
and ValueError to 422. Swagger UI is served at /docs and OpenAPI at /openapi.json.
'''

import os
import re
from datetime import date
from typing import List, Optional, Union

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, Field

from library_service import Book, LibraryService, Loan, Member

_ISO_DATE_PATTERN = '[0-9]{4}-[0-9]{2}-[0-9]{2}'
_WHOLE_NUMBER_PATTERN = '-?[0-9]+'
_DEFAULT_POPULAR_LIMIT = 5


class BookIn(BaseModel):
    '''Request body for creating or replacing a book.'''

    title: str
    author: str
    isbn: str
    copies: int = Field(..., ge=0)


class BookOut(BaseModel):
    '''Book representation returned by the API.'''

    id: int
    title: str
    author: str
    isbn: str
    copies: int
    available: int


class MemberIn(BaseModel):
    '''Request body for registering a member.'''

    name: str


class MemberOut(BaseModel):
    '''Member representation returned by the API.'''

    id: int
    name: str


class LoanIn(BaseModel):
    '''Request body for borrowing a book.'''

    member_id: int
    book_id: int
    loan_date: date


class ReturnIn(BaseModel):
    '''Request body for returning a loan.'''

    return_date: date


class RenewIn(BaseModel):
    '''Request body for renewing a loan.'''

    renew_date: date


class LoanOut(BaseModel):
    '''Loan representation returned by the API. fine is a JSON number.'''

    id: int
    book_id: int
    member_id: int
    status: str
    loan_date: date
    due_date: date
    return_date: Optional[date] = None
    days_overdue: Optional[int] = None
    fine: Optional[float] = None


class OverdueOut(BaseModel):
    '''One overdue loan with the days late as of the report date and the fine so far.'''

    loan: LoanOut
    days_overdue: int
    fine_so_far: float


class PopularOut(BaseModel):
    '''One popular book with its total loan count.'''

    book: BookOut
    loan_count: int


def _book_out(book: Book) -> BookOut:
    '''Map a domain Book to its API representation.'''
    return BookOut(
        id=book.id,
        title=book.title,
        author=book.author,
        isbn=book.isbn,
        copies=book.copies,
        available=book.available,
    )


def _member_out(member: Member) -> MemberOut:
    '''Map a domain Member to its API representation.'''
    return MemberOut(id=member.id, name=member.name)


def _loan_out(loan: Loan) -> LoanOut:
    '''Map a domain Loan to its API representation.'''
    return LoanOut(
        id=loan.id,
        book_id=loan.book_id,
        member_id=loan.member_id,
        status=loan.status,
        loan_date=loan.loan_date,
        due_date=loan.due_date,
        return_date=loan.return_date,
        days_overdue=loan.days_overdue,
        fine=float(loan.fine) if loan.fine is not None else None,
    )


def _parse_as_of(raw: Optional[str]) -> date:
    '''Parse the as_of query value strictly as YYYY-MM-DD or raise ValueError.'''
    if raw is None or not re.fullmatch(_ISO_DATE_PATTERN, raw):
        raise ValueError('as_of must be a date in YYYY-MM-DD format')
    try:
        return date.fromisoformat(raw)
    except ValueError as exc:
        raise ValueError('as_of must be a valid calendar date') from exc


def _parse_limit(raw: Optional[str]) -> int:
    '''Parse the limit query value as a whole number; absent means the default.'''
    if raw is None:
        return _DEFAULT_POPULAR_LIMIT
    if not re.fullmatch(_WHOLE_NUMBER_PATTERN, raw):
        raise ValueError('limit must be a whole number')
    return int(raw)


def _error_message(exc: Exception) -> str:
    '''Return a safe, human-readable message without internal details.'''
    if exc.args and isinstance(exc.args[0], str):
        return exc.args[0]
    return 'request could not be processed'


def _register_error_handlers(app: FastAPI) -> None:
    '''Map service exceptions to HTTP status codes in one place.

    Registers handlers for KeyError (404), RuntimeError (409) and ValueError (422).
    '''

    @app.exception_handler(KeyError)
    async def _handle_not_found(request: Request, exc: KeyError) -> JSONResponse:
        '''Translate an unknown identifier (KeyError) into a 404 JSON response.

        Parameters: the incoming request and the raised KeyError.
        Returns: a JSONResponse with status 404 and a safe detail message.
        '''
        return JSONResponse(status_code=404, content={'detail': _error_message(exc)})

    @app.exception_handler(RuntimeError)
    async def _handle_conflict(request: Request, exc: RuntimeError) -> JSONResponse:
        '''Translate a business conflict (RuntimeError) into a 409 JSON response.

        Parameters: the incoming request and the raised RuntimeError.
        Returns: a JSONResponse with status 409 and a safe detail message.
        '''
        return JSONResponse(status_code=409, content={'detail': _error_message(exc)})

    @app.exception_handler(ValueError)
    async def _handle_invalid(request: Request, exc: ValueError) -> JSONResponse:
        '''Translate invalid input (ValueError) into a 422 JSON response.

        Parameters: the incoming request and the raised ValueError.
        Returns: a JSONResponse with status 422 and a safe detail message.
        '''
        return JSONResponse(status_code=422, content={'detail': _error_message(exc)})


def create_app(db_path: Union[str, os.PathLike]) -> FastAPI:
    '''Build the FastAPI application backed by the SQLite file at db_path.'''
    service = LibraryService(db_path)
    app = FastAPI(
        title='Library Lending API',
        version='1.0.0',
        description='REST API for small library book lending.',
    )
    _register_error_handlers(app)

    @app.post('/books', status_code=201, response_model=BookOut)
    def create_book(payload: BookIn) -> BookOut:
        '''Add a book with its copy count.'''
        book = service.add_book(payload.title, payload.author, payload.isbn, payload.copies)
        return _book_out(book)

    @app.get('/books', response_model=List[BookOut])
    def list_books(q: Optional[str] = None) -> List[BookOut]:
        '''List all books, or search by title or author when q is given.'''
        books = service.list_books() if q is None else service.search_books(q)
        return [_book_out(book) for book in books]

    @app.get('/books/popular', response_model=List[PopularOut])
    def popular_report(limit: Optional[str] = None) -> List[PopularOut]:
        '''Return the most borrowed books, most loans first. limit defaults to 5.'''
        count = _parse_limit(limit)
        return [
            PopularOut(book=_book_out(book), loan_count=loan_count)
            for book, loan_count in service.popular_books(count)
        ]

    @app.get('/books/{book_id}', response_model=BookOut)
    def get_book(book_id: int) -> BookOut:
        '''Return one book.'''
        return _book_out(service.get_book(book_id))

    @app.put('/books/{book_id}', response_model=BookOut)
    def update_book(book_id: int, payload: BookIn) -> BookOut:
        '''Replace a book's fields. Returns 409 if copies is below the loaned count.'''
        book = service.update_book(
            book_id,
            payload.title,
            payload.author,
            payload.isbn,
            payload.copies,
        )
        return _book_out(book)

    @app.delete('/books/{book_id}', status_code=204)
    def delete_book(book_id: int) -> Response:
        '''Delete a book. Returns 409 while loans are active.'''
        service.delete_book(book_id)
        return Response(status_code=204)

    @app.get('/books/{book_id}/loans', response_model=List[LoanOut])
    def book_loans(book_id: int) -> List[LoanOut]:
        '''Return the full loan history of a book.'''
        return [_loan_out(loan) for loan in service.loans_for_book(book_id)]

    @app.post('/members', status_code=201, response_model=MemberOut)
    def register_member(payload: MemberIn) -> MemberOut:
        '''Register a new member.'''
        return _member_out(service.register_member(payload.name))

    @app.get('/members/{member_id}', response_model=MemberOut)
    def get_member(member_id: int) -> MemberOut:
        '''Return one member.'''
        return _member_out(service.get_member(member_id))

    @app.get('/members/{member_id}/loans', response_model=List[LoanOut])
    def member_loans(member_id: int) -> List[LoanOut]:
        '''Return the full loan history of a member.'''
        return [_loan_out(loan) for loan in service.loans_for_member(member_id)]

    @app.get('/loans/overdue', response_model=List[OverdueOut])
    def overdue_report(as_of: Optional[str] = None) -> List[OverdueOut]:
        '''Return loans overdue as of the given YYYY-MM-DD date. Changes nothing.

        fine_so_far is days_overdue multiplied by the daily fine, not rounded.
        '''
        day = _parse_as_of(as_of)
        rate = service.fine_per_day
        report: List[OverdueOut] = []
        for loan in service.overdue_loans(day):
            days = (day - loan.due_date).days
            report.append(
                OverdueOut(
                    loan=_loan_out(loan),
                    days_overdue=days,
                    fine_so_far=float(days * rate),
                )
            )
        return report

    @app.post('/loans', status_code=201, response_model=LoanOut)
    def borrow(payload: LoanIn) -> LoanOut:
        '''Borrow a book. Returns 409 when no copy is free or the member has 3 active loans.'''
        loan = service.borrow(payload.member_id, payload.book_id, payload.loan_date)
        return _loan_out(loan)

    @app.post('/loans/{loan_id}/return', response_model=LoanOut)
    def return_loan(loan_id: int, payload: ReturnIn) -> LoanOut:
        '''Return a borrowed book and compute overdue days and fine.'''
        return _loan_out(service.return_loan(loan_id, payload.return_date))

    @app.post('/loans/{loan_id}/renew', response_model=LoanOut)
    def renew_loan(loan_id: int, payload: RenewIn) -> LoanOut:
        '''Extend an active loan by the loan period. Returns 409 when returned or overdue.'''
        return _loan_out(service.renew_loan(loan_id, payload.renew_date))

    return app
