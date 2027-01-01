# Library lending module

This package contains two standard-library modules.

- `shelf_books.py` defines `Book(isbn, title, copies)`, which validates its inputs on construction.
- `shelf_loans.py` defines `Library`, an in-memory lending library with `add_book`, `borrow`, `return_book` and `available`.

All state is kept in memory. The modules do not use the network, the file system or the clock.

## Error behaviour

- `Book` raises `ValueError` for an empty isbn or title and for negative copies.
- `Library.add_book` raises `ValueError` if the isbn already exists.
- `Library.borrow` raises `KeyError` for an unknown isbn, and `ValueError` if the member already holds the book or no copy is free.
- `Library.return_book` raises `ValueError` for an unknown isbn or when the member does not hold the book.
- `Library.available` raises `KeyError` for an unknown isbn.

Every failing operation leaves the library records unchanged.
