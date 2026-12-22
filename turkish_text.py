"""Transliterate Turkish letters to plain ASCII letters and convert text files."""

import os

_MAPPING: dict[str, str] = {
    "ç": "c",
    "ğ": "g",
    "ı": "i",
    "ö": "o",
    "ş": "s",
    "ü": "u",
    "Ç": "C",
    "Ğ": "G",
    "İ": "I",
    "Ö": "O",
    "Ş": "S",
    "Ü": "U",
}

_TABLE: dict[int, str] = str.maketrans(_MAPPING)


def transliterate_text(text: str) -> str:
    """Return text with each mapped Turkish letter replaced by its ASCII counterpart."""
    if not isinstance(text, str):
        raise TypeError("text must be a str, not " + type(text).__name__)
    return text.translate(_TABLE)


def convert_file(source: str, target: str) -> None:
    """Read source as UTF-8, transliterate it, and write the result to target as UTF-8.

    The target is overwritten if it exists. The source is never modified.
    Raises ValueError if both paths refer to the same file.
    """
    if os.path.realpath(source) == os.path.realpath(target):
        raise ValueError("source and target must be different files")
    with open(source, "r", encoding="utf-8", newline="") as src:
        content = src.read()
    converted = transliterate_text(content)
    with open(target, "w", encoding="utf-8", newline="") as dst:
        dst.write(converted)
