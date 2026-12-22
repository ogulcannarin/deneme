import random

MIN_SECRET = 1
MAX_SECRET = 100

HIGHER = 'higher'
LOWER = 'lower'
CORRECT = 'correct'


class Game:
    # Holds a hidden secret number and answers guesses with a hint.

    def __init__(self, secret: int) -> None:
        if isinstance(secret, bool) or not isinstance(secret, int):
            raise TypeError('secret must be an integer')
        if not MIN_SECRET <= secret <= MAX_SECRET:
            raise ValueError(
                'secret must be between ' + str(MIN_SECRET) + ' and ' + str(MAX_SECRET)
            )
        self._secret: int = secret
        self.attempts: int = 0

    def guess(self, value: int) -> str:
        if isinstance(value, bool) or not isinstance(value, int):
            raise TypeError('guess must be an integer')
        self.attempts += 1
        if value < self._secret:
            return HIGHER
        if value > self._secret:
            return LOWER
        return CORRECT


def new_secret() -> int:
    return random.randint(MIN_SECRET, MAX_SECRET)
