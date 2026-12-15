"""Book model for the lending library."""


class Book:
    """A library book identified by isbn, with a total number of copies."""

    def __init__(self, isbn: str, title: str, copies: int) -> None:
        if not isinstance(isbn, str) or isbn == '':
            raise ValueError('isbn must be a non-empty string')
        if not isinstance(title, str) or title == '':
            raise ValueError('title must be a non-empty string')
        if not isinstance(copies, int) or isinstance(copies, bool):
            raise ValueError('copies must be an integer')
        if copies < 0:
            raise ValueError('copies must not be negative')
        self.isbn: str = isbn
        self.title: str = title
        self.copies: int = copies
