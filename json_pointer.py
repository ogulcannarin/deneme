"""RFC 6901 JSON Pointer support for plain Python data (dicts, lists, scalars)."""

import copy
from typing import Any

_DECIMAL_DIGITS = '0123456789'


def _check_escapes(token: str) -> None:
    i = 0
    while i < len(token):
        if token[i] == '~':
            if i + 1 >= len(token) or token[i + 1] not in '01':
                raise ValueError('invalid escape in pointer token: ' + repr(token))
            i += 2
        else:
            i += 1


def _parse(pointer: str) -> list[str]:
    if not isinstance(pointer, str):
        raise TypeError('pointer must be a str')
    if pointer == '':
        return []
    if not pointer.startswith('/'):
        raise ValueError('JSON pointer must be empty or start with /')
    tokens: list[str] = []
    for raw in pointer[1:].split('/'):
        _check_escapes(raw)
        tokens.append(raw.replace('~1', '/').replace('~0', '~'))
    return tokens


def _list_index(token: str, length: int, allow_append: bool = False) -> int:
    if allow_append and token == '-':
        return length
    if not token or any(ch not in _DECIMAL_DIGITS for ch in token):
        raise IndexError('invalid list index: ' + repr(token))
    if len(token) > 1 and token[0] == '0':
        raise IndexError('list index has a leading zero: ' + repr(token))
    index = int(token)
    if index >= length:
        raise IndexError('list index out of range: ' + token)
    return index


def _child(node: Any, token: str) -> Any:
    if isinstance(node, dict):
        if token not in node:
            raise KeyError(token)
        return node[token]
    if isinstance(node, list):
        return node[_list_index(token, len(node))]
    raise KeyError(token)


def _navigate(node: Any, tokens: list[str]) -> Any:
    for token in tokens:
        node = _child(node, token)
    return node


def _escape(key: str) -> str:
    return key.replace('~', '~0').replace('/', '~1')


def resolve(doc: Any, pointer: str) -> Any:
    """Return the value addressed by pointer."""
    return _navigate(doc, _parse(pointer))


def set_value(doc: Any, pointer: str, value: Any) -> Any:
    """Return a new document with value set at pointer; the input is not modified."""
    tokens = _parse(pointer)
    if not tokens:
        return value
    new_doc = copy.deepcopy(doc)
    parent = _navigate(new_doc, tokens[:-1])
    last = tokens[-1]
    if isinstance(parent, dict):
        parent[last] = value
    elif isinstance(parent, list):
        index = _list_index(last, len(parent), allow_append=True)
        if index == len(parent):
            parent.append(value)
        else:
            parent[index] = value
    else:
        raise KeyError(last)
    return new_doc


def remove(doc: Any, pointer: str) -> Any:
    """Return a new document without the target at pointer; the input is not modified."""
    tokens = _parse(pointer)
    if not tokens:
        raise ValueError('cannot remove the whole document')
    new_doc = copy.deepcopy(doc)
    parent = _navigate(new_doc, tokens[:-1])
    last = tokens[-1]
    if isinstance(parent, dict):
        if last not in parent:
            raise KeyError(last)
        del parent[last]
    elif isinstance(parent, list):
        del parent[_list_index(last, len(parent))]
    else:
        raise KeyError(last)
    return new_doc


def _collect(node: Any, prefix: str, out: list[str]) -> None:
    if isinstance(node, dict):
        for key, child in node.items():
            path = prefix + '/' + _escape(str(key))
            out.append(path)
            _collect(child, path, out)
    elif isinstance(node, list):
        for index, child in enumerate(node):
            path = prefix + '/' + str(index)
            out.append(path)
            _collect(child, path, out)


def pointers(doc: Any) -> list[str]:
    """Return the pointers of every value inside doc (root excluded), depth-first."""
    out: list[str] = []
    _collect(doc, '', out)
    return out
