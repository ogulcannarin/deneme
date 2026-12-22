"""In-memory lending library built on lib_books.Book."""

from lib_books import Book


class Library:
    """Tracks books, their copies and the members who currently hold a copy."""

    def __init__(self) -> None:
        self._books: dict[str, Book] = {}
        self._loans: dict[str, set[str]] = {}

    def add_book(self, book: Book) -> None:
        if book.isbn in self._books:
            raise ValueError('a book with this isbn already exists')
        self._books[book.isbn] = book
        self._loans[book.isbn] = set()

    def borrow(self, isbn: str, member: str) -> None:
        if isbn not in self._books:
            raise KeyError(isbn)
        book = self._books[isbn]
        holders = self._loans[isbn]
        if member in holders:
            raise ValueError('member already holds this book')
        if len(holders) >= book.copies:
            raise ValueError('no copies available')
        holders.add(member)

    def return_book(self, isbn: str, member: str) -> None:
        holders = self._loans.get(isbn)
        if holders is None or member not in holders:
            raise ValueError('member does not hold this book')
        holders.discard(member)

    def available(self, isbn: str) -> int:
        if isbn not in self._books:
            raise KeyError(isbn)
        return self._books[isbn].copies - len(self._loans[isbn])
