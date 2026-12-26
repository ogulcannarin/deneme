"""IBAN validation and formatting using only the general ISO 13616 rules."""

_MIN_LENGTH: int = 15
_MAX_LENGTH: int = 34
_GROUP_SIZE: int = 4


def _normalize(iban: str) -> str:
    stripped = ''.join(ch for ch in iban if not ch.isspace())
    return ''.join(ch.upper() if ch.isascii() else ch for ch in stripped)


def _is_structurally_valid(normalized: str) -> bool:
    if not (_MIN_LENGTH <= len(normalized) <= _MAX_LENGTH):
        return False
    return all(ch.isascii() and ch.isalnum() for ch in normalized)


def _mod97(normalized: str) -> int:
    rearranged = normalized[4:] + normalized[:4]
    remainder = 0
    for ch in rearranged:
        if ch.isdigit():
            remainder = (remainder * 10 + int(ch)) % 97
        else:
            value = ord(ch) - ord('A') + 10
            remainder = (remainder * 100 + value) % 97
    return remainder


def is_valid_iban(iban: str) -> bool:
    if not isinstance(iban, str):
        return False
    normalized = _normalize(iban)
    if not _is_structurally_valid(normalized):
        return False
    return _mod97(normalized) == 1


def format_iban(iban: str) -> str:
    if not is_valid_iban(iban):
        raise ValueError('invalid IBAN')
    normalized = _normalize(iban)
    groups = [
        normalized[i:i + _GROUP_SIZE]
        for i in range(0, len(normalized), _GROUP_SIZE)
    ]
    return ' '.join(groups)
