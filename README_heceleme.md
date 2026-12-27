# heceleme

A small pure-Python module for Turkish syllabification and line-end hyphenation.

## Functions

- `syllabify(word)`: returns the list of syllables of a Turkish word. Letter case is preserved, and joining the parts gives back the original word. Raises `ValueError` for an empty word, a word without vowels, or a word containing non-letter characters.
- `hyphenate(word, width)`: returns a `(first, rest)` pair. If the word fits within `width`, it returns `(word, '')`. Otherwise it splits at the longest syllable boundary where the first part plus a hyphen fits within `width`. If no boundary fits, it returns `('', word)`.

## Consonant rules

Between two vowels:

- no consonant: split between the vowels
- one consonant: it starts the next syllable
- two consonants: split after the first
- three or more consonants: split before the last one

## Example

```python
from heceleme import syllabify, hyphenate

syllabify('kelime')      # ['ke', 'li', 'me']
hyphenate('kelime', 5)   # ('keli-', 'me')
hyphenate('transfer', 6) # ('trans-', 'fer')
```
