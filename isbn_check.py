_ASCII_DIGITS = '0123456789'
_HYPHEN = '-'
_SPACE = ' '
_ISBN13_LENGTH = 13
_CHECK_DIGIT_INPUT_LENGTH = 12


def _strip_separators(code: str) -> str:
    return code.replace(_HYPHEN, '').replace(_SPACE, '')


def is_valid_isbn13(code: str) -> bool:
    if not isinstance(code, str):
        return False
    try:
        stripped = _strip_separators(code)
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


def check_digit(first12: str) -> int:
    if not isinstance(first12, str):
        raise ValueError('first12 must be a str of exactly 12 ASCII digits')
    if len(first12) != _CHECK_DIGIT_INPUT_LENGTH:
        raise ValueError('first12 must be exactly 12 characters long')
    total = 0
    for index, ch in enumerate(first12):
        if ch not in _ASCII_DIGITS:
            raise ValueError('first12 must contain only ASCII digits 0-9')
        weight = 1 if index % 2 == 0 else 3
        total += int(ch) * weight
    return (10 - total % 10) % 10
