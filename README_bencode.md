# bencode

A strict reader and writer for the bencode format used in torrent files. It uses only the Python standard library and targets Python 3.10+.

## API

- `BencodeError(ValueError)`: raised for any invalid, truncated or non-canonical bencode input.
- `encode(value) -> bytes`: writes `int`, `bytes`, `str` (as UTF-8), `list`, `tuple` (as a list) and `dict` with `str` or `bytes` keys. Dictionary keys are written in raw byte order. Unsupported types, including `bool`, `float`, `None`, `set`, and dict keys that are not `str` or `bytes`, raise `TypeError`. Two keys that encode to the same bytes raise `BencodeError`.
- `decode(data: bytes)`: returns the single value that makes up the whole input. Trailing bytes, truncation and any invalid form raise `BencodeError`.
- `decode_prefix(data: bytes) -> tuple[object, int]`: decodes one value from the start of the input and returns it with the number of bytes consumed. Bytes after the value are ignored.
- `raw_value(data: bytes, key: bytes) -> bytes`: `data` must be exactly one bencoded dictionary. The whole dictionary is validated with the same strict rules as `decode`. The function returns the exact encoded bytes of the value stored under `key`. A missing key raises `KeyError`. Input that is not a dictionary, or that has trailing bytes, raises `BencodeError`.

## Strictness rules

- Integers: no leading zeros, no `-0`, no empty or bare-sign forms, and they must end with `e`.
- Byte strings: the length has no leading zeros, and the declared length must fit the remaining data.
- Dictionaries: keys must be byte strings in strictly ascending raw byte order, so duplicates and unordered keys are rejected. Every key must have a value.
- Nesting deeper than 200 levels raises `BencodeError`.

Integers are arbitrary precision. Large values are converted in chunks, so they do not hit the interpreter's integer-to-string digit limit.

## Example

```python
from bencode import encode, decode

assert encode({'b': [1, 'x'], 'a': b'\x00'}) == b'd1:a1:\x001:bli1e1:xee'
assert decode(b'li1e1:ae') == [1, b'a']
```
