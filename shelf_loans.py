from shelf_books import Book


MAX_LOANS_PER_MEMBER: int = 2


class Library:
    """In-memory lending library tracking copies and per-member loans by isbn."""

    def __init__(self) -> None:
        self._titles: dict[str, str] = {}
        self._total: dict[str, int] = {}
        self._loans: dict[str, set[str]] = {}
        self._member_loans: dict[str, set[str]] = {}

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
        member_isbns = self._member_loans.get(member, set())
        if len(member_isbns) >= MAX_LOANS_PER_MEMBER:
            raise ValueError('member already has %d loans: %r' % (MAX_LOANS_PER_MEMBER, member))
        if holders and len(holders) >= self._total[isbn]:
            raise ValueError('no free copy for isbn: %r' % (isbn,))
        # All checks passed: update both indexes together.
        holders.add(member)
        self._member_loans.setdefault(member, set()).add(isbn)

    def return_book(self, isbn: str, member: str) -> None:
        if isbn not in self._total:
            raise ValueError('unknown isbn: %r' % (isbn,))
        holders = self._loans[isbn]
        if member not in holders:
            raise ValueError('member does not hold this isbn: %r' % (isbn,))
        holders.discard(member)
        member_isbns = self._member_loans.get(member)
        if member_isbns is not None:
            member_isbns.discard(isbn)
            if not member_isbns:
                del self._member_loans[member]

    def available(self, isbn: str) -> int:
        if isbn not in self._total:
            raise KeyError(isbn)
        return self._total[isbn] - len(self._loans[isbn])

    def loans_of(self, member: str) -> list[str]:
        return sorted(self._member_loans.get(member, set()))
