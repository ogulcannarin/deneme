# isbn_check

A small standard-library Python module that validates ISBN-13 codes.

## Usage

```python
from isbn_check import is_valid_isbn13

is_valid_isbn13('978-0-306-40615-7')  # True
is_valid_isbn13('978-0-306-40615-6')  # False
```

## Rules

- Hyphens (`-`) at any position, including consecutive ones, are ignored.
- The remaining text must be exactly 13 characters, each one of `0`-`9` (ASCII only).
- Digits are weighted 1, 3, 1, 3, ... from left to right; the weighted sum must be divisible by 10.
- Non-string inputs and malformed codes return `False`. The function never raises an exception and always returns a `bool`.

## Dependencies

Standard library only.
