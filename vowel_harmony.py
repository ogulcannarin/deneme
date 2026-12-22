"""Turkish major vowel harmony (büyük ünlü uyumu) check."""

BACK_VOWELS = frozenset({'a', 'ı', 'o', 'u'})
FRONT_VOWELS = frozenset({'e', 'i', 'ö', 'ü'})


def follows_harmony(word: str) -> bool:
    """Return True if all vowels of a lowercase Turkish word share one backness.

    Words with zero or one vowel are considered harmonious. Non-vowel
    characters are ignored.
    """
    if not isinstance(word, str):
        raise TypeError("word must be str, got " + type(word).__name__)

    seen_back = False
    seen_front = False
    for ch in word:
        if ch in BACK_VOWELS:
            seen_back = True
        elif ch in FRONT_VOWELS:
            seen_front = True
        else:
            continue
        if seen_back and seen_front:
            return False
    return True
