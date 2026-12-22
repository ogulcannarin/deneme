from typing import Iterable

_ASCII_DIGITS = frozenset("0123456789")


def _is_ascii_digits(text: str) -> bool:
    return len(text) > 0 and all(char in _ASCII_DIGITS for char in text)


def _parse_entry(entry: str) -> int:
    if not isinstance(entry, str):
        raise ValueError(f"duration entry must be a string, got {type(entry).__name__}")
    parts = entry.split(":")
    if len(parts) != 2:
        raise ValueError(f"duration entry must have the form H:MM, got {entry!r}")
    hours_text, minutes_text = parts
    if not _is_ascii_digits(hours_text) or not _is_ascii_digits(minutes_text):
        raise ValueError(f"duration entry must contain only digits as H:MM, got {entry!r}")
    hours = int(hours_text)
    minutes = int(minutes_text)
    if minutes >= 60:
        raise ValueError(f"minutes must be less than 60 in duration entry {entry!r}")
    return hours * 60 + minutes


def total_time(entries: Iterable[str]) -> str:
    """Sum 'H:MM' duration strings and return the total as 'H:MM'.

    Minutes are always two digits; hours are unbounded. An empty input yields '0:00'.
    """
    total_minutes = 0
    for entry in entries:
        total_minutes += _parse_entry(entry)
    hours, minutes = divmod(total_minutes, 60)
    return f"{hours}:{minutes:02d}"
