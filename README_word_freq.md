# word_freq

A small standard-library module that reports the most frequent words in a text.

## API

`top_words(text: str, n: int) -> list[tuple[str, int]]`

- A word is a maximal run of characters for which `str.isalpha()` is true. Every other character is a separator.
- Words are split from the original text first, then lower-cased with `str.lower()`. As a result, `'İstanbul'` becomes `'i'` followed by U+0307 and `'stanbul'`.
- Results are sorted by count in descending order. Ties are sorted alphabetically in ascending order.
- At most `n` pairs are returned. If there are fewer distinct words than `n`, all of them are returned.
- `ValueError` is raised when `n` is less than 1. This check runs before any text is processed.
- Empty text, or text without letters, returns an empty list.

## Example

```python
from word_freq import top_words

top_words('Elma elma ELMA pear', 2)
# [('elma', 3), ('pear', 1)]
```
