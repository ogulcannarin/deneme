# Strict bencode reader and writer built on the standard library only.
from typing import Any, Optional

__all__ = ['BencodeError', 'decode', 'decode_prefix', 'encode', 'raw_value']

_MAX_DEPTH = 200
_CHUNK_DIGITS = 2000
_CHUNK_LIMIT = 10 ** _CHUNK_DIGITS

_I = ord('i')
_E = ord('e')
_L = ord('l')
_D = ord('d')
_ZERO = ord('0')
_NINE = ord('9')
_MINUS = ord('-')


class BencodeError(ValueError):
    pass


# ---------------------------------------------------------------- integers

def _decimal_digits(number: int) -> str:
    # number is non-negative. Large values are split so that no single
    # str() conversion exceeds the interpreter's int-to-str digit limit.
    if number < _CHUNK_LIMIT:
        return str(number)
    digit_estimate = int(number.bit_length() * 0.30103) + 1
    split = digit_estimate // 2
    high, low = divmod(number, 10 ** split)
    return _decimal_digits(high) + _decimal_digits(low).zfill(split)


def _int_to_ascii(number: int) -> bytes:
    negative = number < 0
    digits = _decimal_digits(-number if negative else number)
    prefix = '-' if negative else ''
    return (prefix + digits).encode('ascii')


def _digits_to_int(digits: bytes) -> int:
    # digits must already be validated as ASCII decimal digits and non-empty.
    result = 0
    for start in range(0, len(digits), _CHUNK_DIGITS):
        chunk = digits[start:start + _CHUNK_DIGITS]
        result = result * 10 ** len(chunk) + int(chunk)
    return result


# ---------------------------------------------------------------- encoder

def encode(value: Any) -> bytes:
    out: list[bytes] = []
    _encode_into(value, out, 0)
    return b''.join(out)


def _check_depth(depth: int) -> None:
    if depth > _MAX_DEPTH:
        raise BencodeError('nesting deeper than ' + str(_MAX_DEPTH) + ' levels')


def _string_item(raw: bytes) -> bytes:
    return str(len(raw)).encode('ascii') + b':' + raw


def _normalise_keys(mapping: dict) -> list[tuple[bytes, Any]]:
    seen: dict[bytes, Any] = {}
    for raw_key, item in mapping.items():
        if isinstance(raw_key, str):
            key = raw_key.encode('utf-8')
        elif isinstance(raw_key, bytes):
            key = raw_key
        else:
            raise TypeError('dictionary keys must be str or bytes, not ' + type(raw_key).__name__)
        if key in seen:
            raise BencodeError('two dictionary keys encode to the same bytes: ' + repr(key))
        seen[key] = item
    return sorted(seen.items(), key=lambda pair: pair[0])


def _encode_into(value: Any, out: list[bytes], depth: int) -> None:
    if isinstance(value, bool):
        raise TypeError('bool is not a bencode type')
    if isinstance(value, int):
        out.append(b'i' + _int_to_ascii(value) + b'e')
    elif isinstance(value, bytes):
        out.append(_string_item(value))
    elif isinstance(value, str):
        out.append(_string_item(value.encode('utf-8')))
    elif isinstance(value, (list, tuple)):
        _check_depth(depth)
        out.append(b'l')
        for item in value:
            _encode_into(item, out, depth + 1)
        out.append(b'e')
    elif isinstance(value, dict):
        _check_depth(depth)
        entries = _normalise_keys(value)
        out.append(b'd')
        for key, item in entries:
            out.append(_string_item(key))
            _encode_into(item, out, depth + 1)
        out.append(b'e')
    else:
        raise TypeError('unsupported type for bencode: ' + type(value).__name__)


# ---------------------------------------------------------------- parser

def _parse_value(data: bytes, pos: int, depth: int) -> tuple[Any, int]:
    if pos >= len(data):
        raise BencodeError(f'truncated input at offset {pos}')
    head = data[pos]
    if head == _I:
        return _parse_int(data, pos)
    if head == _L:
        return _parse_list(data, pos, depth)
    if head == _D:
        return _parse_dict(data, pos, depth, None)
    if _ZERO <= head <= _NINE:
        return _parse_string(data, pos)
    raise BencodeError(f'invalid leading byte at offset {pos}')


def _parse_int(data: bytes, pos: int) -> tuple[int, int]:
    end = data.find(b'e', pos + 1)
    if end < 0:
        raise BencodeError(f'unterminated integer at offset {pos}')
    body = data[pos + 1:end]
    negative = body[:1] == b'-'
    digits = body[1:] if negative else body
    if not digits or not digits.isdigit():
        raise BencodeError(f'malformed integer at offset {pos}')
    if digits[0] == _ZERO and (len(digits) > 1 or negative):
        raise BencodeError(f'non-canonical integer at offset {pos}')
    value = _digits_to_int(digits)
    return (-value if negative else value), end + 1


def _parse_string(data: bytes, pos: int) -> tuple[bytes, int]:
    colon = data.find(b':', pos)
    if colon < 0:
        raise BencodeError(f'unterminated string length at offset {pos}')
    length_digits = data[pos:colon]
    if not length_digits.isdigit():
        raise BencodeError(f'malformed string length at offset {pos}')
    if length_digits[0] == _ZERO and len(length_digits) > 1:
        raise BencodeError(f'string length has leading zeros at offset {pos}')
    length = _digits_to_int(length_digits)
    start = colon + 1
    stop = start + length
    if stop > len(data):
        raise BencodeError(f'truncated string at offset {pos}')
    return data[start:stop], stop


def _parse_list(data: bytes, pos: int, depth: int) -> tuple[list[Any], int]:
    _check_depth(depth)
    items: list[Any] = []
    pos += 1
    while True:
        if pos >= len(data):
            raise BencodeError('truncated list')
        if data[pos] == _E:
            return items, pos + 1
        item, pos = _parse_value(data, pos, depth + 1)
        items.append(item)


def _parse_dict(
    data: bytes,
    pos: int,
    depth: int,
    spans: Optional[dict[bytes, tuple[int, int]]],
) -> tuple[dict[bytes, Any], int]:
    _check_depth(depth)
    result: dict[bytes, Any] = {}
    previous: Optional[bytes] = None
    pos += 1
    while True:
        if pos >= len(data):
            raise BencodeError('truncated dictionary')
        if data[pos] == _E:
            return result, pos + 1
        if not (_ZERO <= data[pos] <= _NINE):
            raise BencodeError(f'dictionary key must be a byte string at offset {pos}')
        key, pos = _parse_string(data, pos)
        if previous is not None and key <= previous:
            raise BencodeError('dictionary keys must be unique and in ascending byte order')
        if pos >= len(data):
            raise BencodeError('truncated dictionary')
        if data[pos] == _E:
            raise BencodeError('dictionary key has no value')
        value_start = pos
        value, pos = _parse_value(data, pos, depth + 1)
        if spans is not None:
            spans[key] = (value_start, pos)
        result[key] = value
        previous = key


def _as_bytes(data: Any) -> bytes:
    if isinstance(data, bytes):
        return data
    if isinstance(data, bytearray):
        return bytes(data)
    raise TypeError('data must be bytes, not ' + type(data).__name__)


# ---------------------------------------------------------------- public API

def decode(data: bytes) -> Any:
    raw = _as_bytes(data)
    value, end = _parse_value(raw, 0, 0)
    if end != len(raw):
        raise BencodeError(f'{len(raw) - end} trailing byte(s) after value')
    return value


def decode_prefix(data: bytes) -> tuple[Any, int]:
    raw = _as_bytes(data)
    value, end = _parse_value(raw, 0, 0)
    return value, end


def raw_value(data: bytes, key: bytes) -> bytes:
    if isinstance(data, bytearray):
        data = bytes(data)
    if not isinstance(data, bytes) or not data or data[0] != _D:
        raise BencodeError('data is not a bencoded dictionary')
    lookup: Any = key.encode('utf-8') if isinstance(key, str) else key
    spans: dict[bytes, tuple[int, int]] = {}
    _, end = _parse_dict(data, 0, 0, spans)
    if end != len(data):
        raise BencodeError(f'{len(data) - end} trailing byte(s) after dictionary')
    if not isinstance(lookup, bytes) or lookup not in spans:
        raise KeyError(key)
    start, stop = spans[lookup]
    return data[start:stop]
