import math
from fractions import Fraction
from typing import Any


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def type_name(value: Any) -> str:
    if value is None:
        return 'null'
    if isinstance(value, bool):
        return 'boolean'
    if isinstance(value, int):
        return 'integer'
    if isinstance(value, float):
        return 'integer' if value.is_integer() else 'number'
    if isinstance(value, str):
        return 'string'
    if isinstance(value, list):
        return 'array'
    if isinstance(value, dict):
        return 'object'
    raise TypeError('not a JSON value: ' + type(value).__name__)


def equal(a: Any, b: Any) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return isinstance(a, bool) and isinstance(b, bool) and a == b
    if _is_number(a) or _is_number(b):
        return _is_number(a) and _is_number(b) and a == b
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, str) or isinstance(b, str):
        return isinstance(a, str) and isinstance(b, str) and a == b
    if isinstance(a, list):
        if not isinstance(b, list) or len(a) != len(b):
            return False
        return all(equal(x, y) for x, y in zip(a, b))
    if isinstance(a, dict):
        if not isinstance(b, dict) or a.keys() != b.keys():
            return False
        return all(equal(a[key], b[key]) for key in a)
    return False


def _exact(number: Any) -> Fraction:
    if isinstance(number, int):
        return Fraction(number)
    return Fraction(repr(number))


def is_multiple(value: Any, step: Any) -> bool:
    if isinstance(value, float) and not math.isfinite(value):
        return False
    if isinstance(step, float) and not math.isfinite(step):
        return False
    return _exact(value) % _exact(step) == 0


def clone_json(value: Any) -> Any:
    holder: list[Any] = [None]
    stack: list[tuple[Any, Any, Any]] = [(value, holder, 0)]
    while stack:
        source, container, key = stack.pop()
        if isinstance(source, dict):
            copied: dict[str, Any] = {}
            for name in source:
                copied[name] = None
            container[key] = copied
            for name, item in source.items():
                stack.append((item, copied, name))
        elif isinstance(source, list):
            copied_list: list[Any] = [None] * len(source)
            container[key] = copied_list
            for index, item in enumerate(source):
                stack.append((item, copied_list, index))
        else:
            container[key] = source
    return holder[0]
