from shelf_books import Book


class Library:
    """In-memory lending library tracking copies and per-member loans by isbn."""

    def __init__(self) -> None:
        self._titles: dict[str, str] = {}
        self._total: dict[str, int] = {}
        self._loans: dict[str, set[str]] = {}

    def add_book(self, book: Book) -> None:
        if not isinstance(book, Book):
            raise TypeError('book must be a Book')
        if book.isbn in self._total:
            raise ValueError('isbn already exists: %r' % (book.isbn,))
        # Copy the values out of the Book so later external changes do not affect the library.
        self._titles[book.isbn] = book.title
        self._total[book.isbn] = book.copies
        self._loans[book.isbn] = set()

    def borrow(self, isbn: str, member: str) -> None:
        if isbn not in self._total:
            raise KeyError(isbn)
        holders = self._loans[isbn]
        if member in holders:
            raise ValueError('member already holds this isbn: %r' % (isbn,))
        if len(holders) >= self._total[isbn]:
            raise ValueError('no free copy for isbn: %r' % (isbn,))
        holders.add(member)

    def return_book(self, isbn: str, member: str) -> None:
        if isbn not in self._total:
            raise ValueError('unknown isbn: %r' % (isbn,))
        holders = self._loans[isbn]
        if member not in holders:
            raise ValueError('member does not hold this isbn: %r' % (isbn,))
        holders.discard(member)

    def available(self, isbn: str) -> int:
        if isbn not in self._total:
            raise KeyError(isbn)
        return self._total[isbn] - len(self._loans[isbn])
