class Hangman:
    def __init__(self, word: str, lives: int) -> None:
        if not isinstance(word, str) or not word:
            raise ValueError('word must be a non-empty string')
        if isinstance(lives, bool) or not isinstance(lives, int) or lives < 0:
            raise ValueError('lives must be a non-negative integer')
        self._word: str = word
        self._lives: int = lives
        self._guessed: set[str] = set()
        self._state: str = 'playing'
        self._refresh_state()

    @property
    def lives(self) -> int:
        return self._lives

    @property
    def state(self) -> str:
        return self._state

    def guess(self, letter: str) -> bool:
        if not isinstance(letter, str) or len(letter) != 1:
            raise ValueError('letter must be a single character')
        if self._state != 'playing':
            return letter in self._word
        if letter in self._word:
            self._guessed.add(letter)
            self._refresh_state()
            return True
        self._lives -= 1
        self._refresh_state()
        return False

    def masked(self) -> str:
        return ''.join(c if c in self._guessed else '_' for c in self._word)

    def _refresh_state(self) -> None:
        if all(c in self._guessed for c in self._word):
            self._state = 'won'
        elif self._lives <= 0:
            self._state = 'lost'
        else:
            self._state = 'playing'
