"""Validate, normalize and display Turkish mobile phone numbers."""

from __future__ import annotations

_IGNORED_CHARS = frozenset(" -.()")
_DIGITS = frozenset("0123456789")


def _national_number(text: str) -> str:
    """Return the 10-digit national mobile number or raise ValueError."""
    if not isinstance(text, str):
        raise ValueError("phone number must be a string")

    has_plus = text.startswith("+")
    body = text[1:] if has_plus else text

    digit_chars: list[str] = []
    for ch in body:
        if ch in _IGNORED_CHARS:
            continue
        if ch not in _DIGITS:
            raise ValueError(f"invalid character {ch!r} in phone number")
        digit_chars.append(ch)
    digits = "".join(digit_chars)

    if has_plus:
        if len(digits) == 12 and digits.startswith("90"):
            national = digits[2:]
        else:
            raise ValueError("invalid phone number after '+'")
    elif len(digits) == 10:
        national = digits
    elif len(digits) == 11 and digits.startswith("0"):
        national = digits[1:]
    elif len(digits) == 12 and digits.startswith("90"):
        national = digits[2:]
    elif len(digits) == 14 and digits.startswith("0090"):
        national = digits[4:]
    else:
        raise ValueError("invalid phone number length or prefix")

    if len(national) != 10 or national[0] != "5":
        raise ValueError("national number must be 10 digits starting with 5")
    return national


def normalize(text: str) -> str:
    """Return the phone number in the form '+905XXXXXXXXX'."""
    return "+90" + _national_number(text)


def display(text: str) -> str:
    """Return the phone number in the form '05XX XXX XX XX'."""
    national = _national_number(text)
    return "0" + national[0:3] + " " + national[3:6] + " " + national[6:8] + " " + national[8:10]


def clean_list(items: list[str]) -> tuple[list[str], list[str]]:
    """Split items into unique normalized valid numbers and invalid inputs.

    The first list holds normalized valid numbers in first-seen order without
    duplicates. The second list holds the invalid inputs as received, in order.
    The input sequence is not modified.
    """
    valid: list[str] = []
    invalid: list[str] = []
    seen: set[str] = set()
    for item in items:
        try:
            normalized = normalize(item)
        except ValueError:
            invalid.append(item)
            continue
        if normalized not in seen:
            seen.add(normalized)
            valid.append(normalized)
    return valid, invalid
