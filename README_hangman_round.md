# Hangman

A small pure-Python Hangman game engine in `hangman_round.py`.

## Usage

```python
from hangman_round import Hangman

game = Hangman('kitap', 3)
game.guess('k')   # True, lives stay 3
game.masked()     # 'k____'
game.guess('z')   # False, lives become 2
game.lives        # 2
game.state        # 'playing'
```

## API

- `Hangman(word, lives)`: creates a game. `word` must be a non-empty string and `lives` a non-negative integer.
- `guess(letter) -> bool`: returns True if the letter is in the word. Otherwise it returns False and removes one life on every call, including repeated guesses of the same letter.
- `masked() -> str`: returns the word with guessed letters shown and the others replaced by `_`.
- `lives` (read-only property): the remaining lives as an int.
- `state` (read-only property): `'playing'`, `'won'` or `'lost'`.

Letter matching is case-sensitive. Guesses made after the game has ended do not change the lives or state.
