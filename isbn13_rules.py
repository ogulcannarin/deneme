"""ISBN-13 validation rules using only the standard library."""

_DIGITS = "0123456789"
_HYPHEN = "-"


def is_valid_isbn13(code: str) -> bool:
    """Return True when code is a valid ISBN-13, ignoring hyphens.

    Non-string input returns False. After removing all hyphens, exactly 13
    characters from '0123456789' must remain. The weighted sum with weights
    1, 3, 1, 3, ... from the left must be divisible by 10. This function
    never raises.
    """
    if not isinstance(code, str):
        return False
    stripped = code.replace(_HYPHEN, "")
    if len(stripped) != 13:
        return False
    for ch in stripped:
        if ch not in _DIGITS:
            return False
    total = 0
    for index, ch in enumerate(stripped):
        weight = 1 if index % 2 == 0 else 3
        total += int(ch) * weight
    return total % 10 == 0
