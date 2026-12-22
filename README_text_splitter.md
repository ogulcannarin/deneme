# Metin İstatistikleri

Standard-library-only Python module for simple text statistics.

## Modules

- `text_splitter.py`
  - `words(text)`: splits on any whitespace, strips edge punctuation `.,!?;:"'()` from each part, drops empty parts, and keeps order.
  - `sentences(text)`: splits after each `.`, `!` or `?` run, keeps the terminator at the end of each sentence, strips surrounding whitespace, and drops empty sentences.
- `word_metrics.py`
  - `summary(text)`: returns a dict with `words`, `sentences` and `avg_word_length`. The average is the mean word length rounded to 2 decimals, returned as a float, or `0.0` when there are no words.

## Usage

```python
from text_splitter import sentences, words
from word_metrics import summary

words("a b\tc\nd")          # ['a', 'b', 'c', 'd']
sentences("Bir. İki!")       # ['Bir.', 'İki!']
summary("a bb bb")           # {'words': 3, 'sentences': 1, 'avg_word_length': 1.67}
```
