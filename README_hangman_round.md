# Hangman round

A small in-memory Hangman game implemented in `hangman_round.py`.

## Usage

```python
from hangman_round import Hangman

game = Hangman('kitap', 5)
game.guess('k')   # True, lives stay at 5
game.guess('z')   # False, lives drop to 4
print(game.masked())  # k____
print(game.lives)     # 4
print(game.state)     # playing
```

## API

- `Hangman(word, lives)`: `word` must be a non-empty string, `lives` an integer of at least 1.
- `guess(letter)`: takes a single-character string. Returns `True` if the letter is in the word (no life lost). Returns `False` otherwise and costs one life on every call, including repeats.
- `masked()`: returns the word with unrevealed characters shown as `_`.
- `lives`: remaining lives.
- `state`: `'playing'`, `'won'`, or `'lost'`.

Matching is case-sensitive. Once the game has ended (`'won'` or `'lost'`), further guesses are ignored and return `False` without changing `lives` or `state`.

The module uses only the Python standard library and keeps all state in memory.
