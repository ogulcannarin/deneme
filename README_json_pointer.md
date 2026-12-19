# json_pointer

RFC 6901 JSON Pointer support for plain Python data (dicts, lists and scalars), using only the standard library.

## Functions

- resolve(doc, pointer) returns the value addressed by the pointer.
- set_value(doc, pointer, value) returns a new document with the value set; the input is not modified. The empty pointer returns value.
- remove(doc, pointer) returns a new document without the target; the input is not modified. The empty pointer raises ValueError.
- pointers(doc) returns the pointers of every value inside the document, depth-first, in document order. The root is excluded.

## Behaviour

- Pointer syntax is validated before navigation: a pointer must be empty or start with a slash, and every tilde must be followed by 0 or 1. Otherwise ValueError is raised.
- Escapes are decoded in the order ~1 then ~0.
- List tokens must be decimal indexes without leading zeros. Out-of-range indexes and the dash token (except for set_value) raise IndexError.
- Missing dict keys, and attempts to step into scalars or None, raise KeyError.

## Example

    doc = {'a/b': [10, {'~k': 1}]}
    pointers(doc)  # ['/a~1b', '/a~1b/0', '/a~1b/1', '/a~1b/1/~0k']
    resolve(doc, '/a~1b/1/~0k')  # 1
