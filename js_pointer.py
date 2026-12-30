from typing import Any


class PointerError(ValueError):
    """Raised when a JSON Pointer is malformed or does not resolve."""


def escape(part: str) -> str:
    return part.replace('~', '~0').replace('/', '~1')


def join(parts: list[str | int]) -> str:
    return ''.join('/' + escape(str(part)) for part in parts)


def unescape(token: str) -> str:
    return token.replace('~1', '/').replace('~0', '~')


def tokens(pointer: str) -> list[str]:
    if pointer == '':
        return []
    if not pointer.startswith('/'):
        raise PointerError('pointer must be empty or start with a slash: ' + pointer)
    return [unescape(token) for token in pointer[1:].split('/')]


def _array_index(token: str, length: int) -> int:
    if not (token.isascii() and token.isdigit()):
        raise PointerError('invalid array index: ' + token)
    if len(token) > 1 and token[0] == '0':
        raise PointerError('array index has a leading zero: ' + token)
    index = int(token)
    if index >= length:
        raise PointerError('array index out of range: ' + token)
    return index


def resolve(document: Any, pointer: str) -> Any:
    current = document
    for token in tokens(pointer):
        if isinstance(current, dict):
            if token not in current:
                raise PointerError('missing key: ' + token)
            current = current[token]
        elif isinstance(current, list):
            current = current[_array_index(token, len(current))]
        else:
            raise PointerError('cannot descend into a scalar at: ' + token)
    return current
