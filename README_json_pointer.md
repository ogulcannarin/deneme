# json_pointer

RFC 6901 JSON Pointer support for plain Python data (dicts, lists and scalars), using only the standard library.

## API

- `resolve(doc, pointer)` returns the value at the pointer.
- `set_value(doc, pointer, value)` returns a new document with the value set. The input is not modified.
- `remove_item(doc, pointer)` returns a new document without the target. The input is not modified.
- `pointers(doc)` returns the pointers of every value inside the document, depth-first in document order, with the root excluded.

## Pointer rules

- The empty pointer refers to the whole document. Any other pointer must start with `/`.
- `~1` decodes to `/` and `~0` decodes to `~`, applied in that order. Any other `~` sequence raises `ValueError`.
- In a list, a token must be a decimal index without leading zeros. Anything else raises `IndexError`.
- A missing dict key, or stepping into a scalar, raises `KeyError`.

## Errors

All errors are builtin exception types: `ValueError`, `KeyError` or `IndexError`.
