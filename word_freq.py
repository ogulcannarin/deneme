"""Word frequency utilities using only the Python standard library.

A word is a maximal run of characters for which str.isalpha() is true.
All other characters act as separators. Words are split from the original
text first and only then lower-cased with str.lower().
"""

from collections import Counter


def _split_words(text: str) -> list[str]:
    words: list[str] = []
    current: list[str] = []
    for ch in text:
        if ch.isalpha():
            current.append(ch)
        elif current:
            words.append("".join(current))
            current = []
    if current:
        words.append("".join(current))
    return words


def top_words(text: str, n: int) -> list[tuple[str, int]]:
    if n < 1:
        raise ValueError("n must be at least 1")
    counts = Counter(word.lower() for word in _split_words(text))
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:n]
