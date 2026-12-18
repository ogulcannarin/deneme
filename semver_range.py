import re
from typing import Optional

Version = tuple[int, int, int, tuple[str, ...]]
Comparator = tuple[str, Version]
Alternative = tuple[list[Comparator], list[Version]]

_VERSION_PATTERN = re.compile(
    r'v?(0|[1-9][0-9]*)[.](0|[1-9][0-9]*)[.](0|[1-9][0-9]*)'
    r'(?:-([0-9A-Za-z-]+(?:[.][0-9A-Za-z-]+)*))?'
    r'(?:[+]([0-9A-Za-z-]+(?:[.][0-9A-Za-z-]+)*))?'
)

_OPERATORS = ('>=', '<=', '>', '<', '=', '^', '~')


def parse_version(text: str) -> Version:
    if not isinstance(text, str):
        raise ValueError('version must be a string: ' + repr(text))
    match = _VERSION_PATTERN.fullmatch(text)
    if match is None:
        raise ValueError('invalid semantic version: ' + repr(text))
    prerelease = match.group(4)
    identifiers: tuple[str, ...] = ()
    if prerelease is not None:
        identifiers = tuple(prerelease.split('.'))
        for identifier in identifiers:
            if identifier.isdigit() and len(identifier) > 1 and identifier[0] == '0':
                raise ValueError('leading zero in numeric prerelease identifier: ' + repr(text))
    return int(match.group(1)), int(match.group(2)), int(match.group(3)), identifiers


def _precedence_key(version: Version) -> tuple:
    major, minor, patch, identifiers = version
    release_flag = 0 if identifiers else 1
    ids = tuple((0, int(i)) if i.isdigit() else (1, i) for i in identifiers)
    return (major, minor, patch, release_flag, ids)


def compare(a: str, b: str) -> int:
    key_a = _precedence_key(parse_version(a))
    key_b = _precedence_key(parse_version(b))
    if key_a < key_b:
        return -1
    if key_a > key_b:
        return 1
    return 0


def _holds(operator: str, left: tuple, right: tuple) -> bool:
    if operator == '>=':
        return left >= right
    if operator == '>':
        return left > right
    if operator == '<=':
        return left <= right
    if operator == '<':
        return left < right
    return left == right


def _parse_comparator(token: str) -> tuple[list[Comparator], Version]:
    operator = ''
    for candidate in _OPERATORS:
        if token.startswith(candidate):
            operator = candidate
            break
    version = parse_version(token[len(operator):])
    major, minor, patch, _ = version
    if operator in ('', '='):
        return [('=', version)], version
    if operator in ('>=', '>', '<=', '<'):
        return [(operator, version)], version
    upper: Version
    if operator == '^':
        if major > 0:
            upper = (major + 1, 0, 0, ())
        elif minor > 0:
            upper = (0, minor + 1, 0, ())
        else:
            upper = (0, 0, patch + 1, ())
        return [('>=', version), ('<', upper)], version
    upper = (major, minor + 1, 0, ())
    return [('>=', version), ('<', upper)], version


def _parse_range(range_expr: str) -> list[Alternative]:
    if not isinstance(range_expr, str):
        raise ValueError('range must be a string: ' + repr(range_expr))
    alternatives: list[Alternative] = []
    for alternative_text in range_expr.split('||'):
        tokens = alternative_text.split()
        if not tokens:
            raise ValueError('empty range or alternative: ' + repr(range_expr))
        comparators: list[Comparator] = []
        named: list[Version] = []
        for token in tokens:
            parsed_comparators, version = _parse_comparator(token)
            comparators.extend(parsed_comparators)
            named.append(version)
        alternatives.append((comparators, named))
    return alternatives


def _satisfies_parsed(version: Version, alternatives: list[Alternative]) -> bool:
    key = _precedence_key(version)
    release_core = version[:3]
    for comparators, named in alternatives:
        if version[3]:
            admitted = any(bool(n[3]) and n[:3] == release_core for n in named)
            if not admitted:
                continue
        if all(_holds(op, key, _precedence_key(bound)) for op, bound in comparators):
            return True
    return False


def satisfies(version: str, range_expr: str) -> bool:
    parsed = parse_version(version)
    alternatives = _parse_range(range_expr)
    return _satisfies_parsed(parsed, alternatives)


def max_satisfying(versions: list[str], range_expr: str) -> Optional[str]:
    alternatives = _parse_range(range_expr)
    best: Optional[str] = None
    best_key: Optional[tuple] = None
    for candidate in versions:
        parsed = parse_version(candidate)
        if not _satisfies_parsed(parsed, alternatives):
            continue
        key = _precedence_key(parsed)
        if best_key is None or key > best_key:
            best = candidate
            best_key = key
    return best
