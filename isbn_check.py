_ASCII_DIGITS = '0123456789'
_HYPHEN = '-'
_ISBN13_LENGTH = 13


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
