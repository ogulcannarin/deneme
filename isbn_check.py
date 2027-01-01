import re

_ASCII_DIGITS = '0123456789'
_HYPHEN = '-'
_UNREADABLE = '?'
_ISBN13_LENGTH = 13
_ISBN10_LENGTH = 10
_ISBN10_CHECK_X = 'X'
_ISBN10_CHECK_X_VALUE = 10
_ISBN13_PREFIX = '978'

# Candidate: a maximal run of ASCII digits and hyphens with an optional trailing uppercase X.
# The lookbehind/lookahead reject candidates glued to a longer digit, hyphen or X run.
# Non-nested character classes keep the scan linear.
_ISBN_CANDIDATE = re.compile(r'(?<![0-9X\-])[0-9\-]+X?(?![0-9X\-])')


def is_valid_isbn13(code: str) -> bool:
    if not isinstance(code, str):
        return False
    try:
        stripped = code.replace(_HYPHEN, '')
        if len(stripped) != _ISBN13_LENGTH:
            return False
        total = 0
        for index, ch in enumerate(stripped):
            if ch not in _ASCII_DIGITS:
                return False
            weight = 1 if index % 2 == 0 else 3
            total += int(ch) * weight
        return total % 10 == 0
    except Exception:
        return False


def _strip_hyphens(code: str) -> str:
    return code.replace(_HYPHEN, '')


def is_valid_isbn10(code: str) -> bool:
    if not isinstance(code, str):
        return False
    stripped = _strip_hyphens(code)
    if len(stripped) != _ISBN10_LENGTH:
        return False
    total = 0
    for index, ch in enumerate(stripped):
        if index == _ISBN10_LENGTH - 1 and ch == _ISBN10_CHECK_X:
            value = _ISBN10_CHECK_X_VALUE
        elif ch in _ASCII_DIGITS:
            value = int(ch)
        else:
            return False
        total += value * (_ISBN10_LENGTH - index)
    return total % 11 == 0


def isbn10_to_isbn13(code: str) -> str:
    if not is_valid_isbn10(code):
        raise ValueError('invalid ISBN-10: ' + repr(code))
    stripped = _strip_hyphens(code)
    body = _ISBN13_PREFIX + stripped[:9]
    total = 0
    for index, ch in enumerate(body):
        weight = 1 if index % 2 == 0 else 3
        total += int(ch) * weight
    check_digit = (10 - total % 10) % 10
    return body + str(check_digit)


def recover_isbn13(code: str) -> str:
    if not isinstance(code, str):
        raise ValueError('invalid ISBN-13 with one unreadable digit: ' + repr(code))
    stripped = _strip_hyphens(code)
    if len(stripped) != _ISBN13_LENGTH:
        raise ValueError('invalid ISBN-13 with one unreadable digit: ' + repr(code))
    if stripped.count(_UNREADABLE) != 1:
        raise ValueError('expected exactly one unreadable digit: ' + repr(code))
    for ch in stripped:
        if ch != _UNREADABLE and ch not in _ASCII_DIGITS:
            raise ValueError('invalid character in ISBN-13: ' + repr(code))
    candidates = []
    for digit in _ASCII_DIGITS:
        candidate = stripped.replace(_UNREADABLE, digit)
        if is_valid_isbn13(candidate):
            candidates.append(candidate)
    if len(candidates) != 1:
        raise ValueError('could not recover a unique ISBN-13: ' + repr(code))
    return candidates[0]


def find_isbns(text: str) -> list[str]:
    """Return every valid ISBN-10 or ISBN-13 found in text, in order of appearance.

    Each result is the substring exactly as written (hyphens kept); hyphens at the
    edges of a match are not part of the ISBN and are trimmed. Duplicates are kept.
    Only codes that pass the existing check-digit validators are returned.
    Separators are hyphens only; a trailing uppercase 'X' is accepted only for the
    10-character form. Non-string input (None, int, bytes, list, ...) returns [].
    """
    if not isinstance(text, str):
        return []
    found: list[str] = []
    for match in _ISBN_CANDIDATE.finditer(text):
        core = match.group().strip(_HYPHEN)
        if not core:
            continue
        if is_valid_isbn13(core) or is_valid_isbn10(core):
            found.append(core)
    return found
