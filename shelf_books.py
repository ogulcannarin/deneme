class Book:
    """A book identified by isbn, with a title and a number of physical copies."""

    def __init__(self, isbn: str, title: str, copies: int) -> None:
        if not isinstance(isbn, str):
            raise TypeError('isbn must be a str')
        if not isinstance(title, str):
            raise TypeError('title must be a str')
        if isinstance(copies, bool) or not isinstance(copies, int):
            raise TypeError('copies must be an int')
        if isbn == '':
            raise ValueError('isbn must not be empty')
        if title == '':
            raise ValueError('title must not be empty')
        if copies < 0:
            raise ValueError('copies must not be negative')
        self.isbn: str = isbn
        self.title: str = title
        self.copies: int = copies

    def __repr__(self) -> str:
        return 'Book(isbn=%r, title=%r, copies=%r)' % (self.isbn, self.title, self.copies)
