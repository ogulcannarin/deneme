# vowel_harmony

A small pure-Python module that checks Turkish major vowel harmony (büyük ünlü uyumu).

## Usage

```python
from vowel_harmony import follows_harmony

follows_harmony('bal')    # True  (back vowels only)
follows_harmony('kitap')  # False (front and back vowels mixed)
follows_harmony('brk')    # True  (no vowels)
```

## Rules

- Back vowels: `a`, `ı`, `o`, `u`.
- Front vowels: `e`, `i`, `ö`, `ü`.
- `ı` (dotless i) and `i` are treated as different vowels.
- A word is harmonious when all of its vowels are back or all are front. Words with zero or one vowel are harmonious.
- Consonants and other characters are ignored.
- The empty string returns `True`.
- Passing a non-`str` value raises `TypeError`.

## Assumptions

Input is expected to be lowercase Turkish. Uppercase vowels (for example `'A'` or `'Ö'`) are not normalized and are ignored by the check.
