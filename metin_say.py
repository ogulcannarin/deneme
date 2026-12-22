import re
from collections import Counter
from typing import Iterable

_KELIME_DESENI = re.compile(r"[^\W_]+(?:'[^\W_]+)*")


def kelimeler(metin: str) -> list[str]:
    """Return the lowercased words of the text in order of appearance.

    Words are runs of letters and digits; a single apostrophe between two
    letters or digits is kept inside the word.
    """
    return [eslesme.group(0).lower() for eslesme in _KELIME_DESENI.finditer(metin)]


def en_cok(metin: str, n: int, haric: Iterable[str] = ()) -> list[tuple[str, int]]:
    """Return the n most frequent words as (word, count) tuples.

    Ordering is by descending count, then alphabetically. Words listed in
    haric are ignored, compared case-insensitively.
    """
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("n pozitif bir tam sayı olmalı")
    yasakli = {ogu.strip().lower() for ogu in haric}
    sayac: Counter[str] = Counter(
        kelime for kelime in kelimeler(metin) if kelime not in yasakli
    )
    sirali = sorted(sayac.items(), key=lambda oge: (-oge[1], oge[0]))
    return sirali[:n]
