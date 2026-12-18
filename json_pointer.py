import copy
import re
from typing import Any

_ESCAPE_CHECK = re.compile(r"~(?![01])")
_INDEX = re.compile(r"0|[1-9][0-9]*")


def _decode(token: str) -> str:
    if _ESCAPE_CHECK.search(token):
        raise ValueError(f"invalid '~' escape in reference token {token!r}")
    return token.replace("~1", "/").replace("~0", "~")


def _tokenize(pointer: str) -> list[str]:
    if not isinstance(pointer, str):
        raise TypeError("pointer must be a str")
    if pointer == "":
        return []
    if not pointer.startswith("/"):
        raise ValueError(f"pointer must be empty or start with '/': {pointer!r}")
    return [_decode(part) for part in pointer[1:].split("/")]


def _list_index(token: str) -> int:
    if _INDEX.fullmatch(token) is None:
        raise IndexError(f"invalid list index {token!r}")
    return int(token)


def _child(container: Any, token: str) -> Any:
    if isinstance(container, dict):
        if token in container:
            return container[token]
        raise KeyError(token)
    if isinstance(container, list):
        idx = _list_index(token)
        if idx >= len(container):
            raise IndexError(f"list index {idx} out of range")
        return container[idx]
    raise KeyError(token)


def _set(container: Any, tokens: list[str], value: Any) -> None:
    tok = tokens[0]
    last = len(tokens) == 1
    if isinstance(container, dict):
        if last:
            container[tok] = value
            return
        if tok not in container:
            raise KeyError(tok)
        _set(container[tok], tokens[1:], value)
        return
    if isinstance(container, list):
        if last and tok == "-":
            container.append(value)
            return
        idx = _list_index(tok)
        if idx >= len(container):
            raise IndexError(f"list index {idx} out of range")
        if last:
            container[idx] = value
        else:
            _set(container[idx], tokens[1:], value)
        return
    raise KeyError(tok)


def _remove(container: Any, tokens: list[str]) -> None:
    tok = tokens[0]
    last = len(tokens) == 1
    if isinstance(container, dict):
        if tok not in container:
            raise KeyError(tok)
        if last:
            del container[tok]
        else:
            _remove(container[tok], tokens[1:])
        return
    if isinstance(container, list):
        idx = _list_index(tok)
        if idx >= len(container):
            raise IndexError(f"list index {idx} out of range")
        if last:
            del container[idx]
        else:
            _remove(container[idx], tokens[1:])
        return
    raise KeyError(tok)


def resolve(doc: Any, pointer: str) -> Any:
    """Return the value at the JSON Pointer ``pointer`` within ``doc``."""
    current = doc
    for tok in _tokenize(pointer):
        current = _child(current, tok)
    return current


def set_value(doc: Any, pointer: str, value: Any) -> Any:
    """Return a new document with ``value`` set at ``pointer``; ``doc`` is not modified."""
    tokens = _tokenize(pointer)
    if not tokens:
        return value
    root = copy.deepcopy(doc)
    _set(root, tokens, copy.deepcopy(value))
    return root


def remove_item(doc: Any, pointer: str) -> Any:
    """Return a new document without the target at ``pointer``; ``doc`` is not modified."""
    tokens = _tokenize(pointer)
    if not tokens:
        raise ValueError("cannot remove the whole document")
    root = copy.deepcopy(doc)
    _remove(root, tokens)
    return root


def _escape(key: str) -> str:
    return key.replace("~", "~0").replace("/", "~1")


def _walk(node: Any, prefix: str, out: list[str]) -> None:
    if isinstance(node, dict):
        for key, child in node.items():
            ptr = prefix + "/" + _escape(str(key))
            out.append(ptr)
            _walk(child, ptr, out)
    elif isinstance(node, list):
        for idx, child in enumerate(node):
            ptr = prefix + "/" + str(idx)
            out.append(ptr)
            _walk(child, ptr, out)


def pointers(doc: Any) -> list[str]:
    """Return the JSON Pointers of every value inside ``doc``, depth-first, root excluded."""
    out: list[str] = []
    _walk(doc, "", out)
    return out
