# word_tally

A single-file, standard-library-only Python module.

## API

`top_words(text: str, n: int) -> list[tuple[str, int]]`

- A word is a maximal run of characters for which `str.isalpha()` is true. All other characters are separators.
- Words are lowercased with `str.lower()` after splitting, and counted case-insensitively in that form.
- Results are sorted by count descending, then by word ascending.
- At most `n` entries are returned. If there are fewer words, all of them are returned. If there are no words, an empty list is returned.
- `n` less than 1 raises `ValueError`.

## Example

```python
from word_tally import top_words

top_words("a a b", 2)  # [('a', 2), ('b', 1)]
```
