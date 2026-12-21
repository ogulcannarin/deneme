class Hangman:
    def __init__(self, word: str, lives: int) -> None:
        if not isinstance(word, str):
            raise TypeError("word must be a string")
        if not word:
            raise ValueError("word must not be empty")
        if isinstance(lives, bool) or not isinstance(lives, int):
            raise TypeError("lives must be an integer")
        if lives < 0:
            raise ValueError("lives must not be negative")
        self._word: str = word.lower()
        self._lives: int = lives
        self._guessed: set[str] = set()

    @property
    def lives(self) -> int:
        return self._lives

    @property
    def state(self) -> str:
        if all(ch in self._guessed for ch in self._word):
            return "won"
        if self._lives <= 0:
            return "lost"
        return "playing"

    def guess(self, letter: str) -> bool:
        if not isinstance(letter, str) or len(letter) != 1:
            raise ValueError("letter must be a single character")
        ch = letter.lower()
        if self.state != "playing":
            return ch in self._word
        if ch in self._guessed:
            return ch in self._word
        self._guessed.add(ch)
        if ch in self._word:
            return True
        self._lives -= 1
        return False

    def masked(self) -> str:
        return "".join(ch if ch in self._guessed else "_" for ch in self._word)
