class Hangman:
    def __init__(self, word: str, lives: int) -> None:
        if not isinstance(word, str) or not word:
            raise ValueError('word must be a non-empty string')
        if not isinstance(lives, int) or isinstance(lives, bool) or lives < 1:
            raise ValueError('lives must be an integer of at least 1')
        self._word: str = word
        self._guessed: set[str] = set()
        self.lives: int = lives
        self.state: str = 'playing'

    def guess(self, letter: str) -> bool:
        if not isinstance(letter, str):
            raise TypeError('letter must be a string')
        if len(letter) != 1:
            raise ValueError('letter must be exactly one character')
        if self.state != 'playing':
            return False
        if letter in self._word:
            self._guessed.add(letter)
            self._update_state()
            return True
        self.lives -= 1
        self._update_state()
        return False

    def masked(self) -> str:
        return ''.join(ch if ch in self._guessed else '_' for ch in self._word)

    def _update_state(self) -> None:
        if all(ch in self._guessed for ch in self._word):
            self.state = 'won'
        elif self.lives <= 0:
            self.state = 'lost'
