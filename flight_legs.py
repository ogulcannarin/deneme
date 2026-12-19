from dataclasses import dataclass

MINUTES_PER_DAY = 1440


@dataclass(frozen=True)
class Leg:
    number: str
    origin: str
    dest: str
    depart: int
    arrive: int

    def __post_init__(self) -> None:
        if self.depart < 0:
            raise ValueError('depart must be non-negative')
        if self.origin == self.dest:
            raise ValueError('origin and dest must differ')
        if self.arrive <= self.depart:
            raise ValueError('arrive must be later than depart')


def clock(minutes: int) -> str:
    if minutes < 0:
        raise ValueError('minutes must be non-negative')
    day, remainder = divmod(minutes, MINUTES_PER_DAY)
    hours, mins = divmod(remainder, 60)
    text = f'{hours:02d}:{mins:02d}'
    if day > 0:
        text = text + '+' + str(day)
    return text
