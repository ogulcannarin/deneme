# Text Statistics

A small standard-library-only Python module pair for simple text statistics.

## Modules

- `phrase_tokens.py`
  - `words(text)`: splits on any whitespace and removes leading and trailing punctuation from each part (`. , ! ? ; : " ' ( )`). Parts that become empty are dropped.
  - `sentences(text)`: cuts the text after each `.`, `!` or `?`, keeping that character, strips surrounding whitespace from each sentence, and drops empty sentences.
- `phrase_metrics.py`
  - `summary(text)`: returns a dict with `words` (word count), `sentences` (sentence count) and `avg_word_length` (mean length of the stripped words, rounded to 2 decimal places as a float; `0.0` when there are no words).

## Usage

```python
from phrase_metrics import summary

summary('Hello world. Bye!')
# {'words': 3, 'sentences': 2, 'avg_word_length': 4.33}
```
