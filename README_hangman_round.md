# Hangman round

This module provides the `Hangman` class in `hangman_round.py`.

## Usage

```python
from hangman_round import Hangman

game = Hangman("kitap", 3)
game.guess("k")   # True
game.guess("z")   # False, lives becomes 2
game.masked()     # "k____"
game.lives        # 2
game.state        # "playing"
```

## Rules

- `guess(letter)` returns `True` if the letter is in the word. Otherwise it returns `False` and costs one life. A wrong letter that was already tried does not cost another life.
- `masked()` shows guessed letters and replaces every other letter with `_`, including every repeated occurrence.
- `lives` is a read-only property with the remaining lives.
- `state` is a read-only property that returns `"won"` when all letters are revealed, `"lost"` when lives reach 0 before winning, and `"playing"` otherwise.
- Letters and words are compared in lowercase.
