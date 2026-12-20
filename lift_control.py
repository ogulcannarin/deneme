from typing import Optional


class Lift:
    def __init__(self, floors: int, start: int = 0) -> None:
        if floors < 2:
            raise ValueError('floors must be at least 2')
        if not 0 <= start < floors:
            raise ValueError('start floor is out of range')
        self.floors: int = floors
        self.floor: int = start
        self.direction: Optional[str] = None
        self._cabin: set[int] = set()
        self._up: set[int] = set()
        self._down: set[int] = set()

    def _check_floor(self, floor: int) -> None:
        if not 0 <= floor < self.floors:
            raise ValueError('floor is out of range')

    def press(self, floor: int) -> None:
        self._check_floor(floor)
        self._cabin.add(floor)

    def call(self, floor: int, direction: str) -> None:
        self._check_floor(floor)
        if direction == 'up':
            if floor == self.floors - 1:
                raise ValueError('cannot call up from the top floor')
            self._up.add(floor)
        elif direction == 'down':
            if floor == 0:
                raise ValueError('cannot call down from the ground floor')
            self._down.add(floor)
        else:
            raise ValueError('direction must be up or down')

    def pending(self) -> list[int]:
        return sorted(self._cabin | self._up | self._down)

    def _any_request(self) -> bool:
        return bool(self._cabin or self._up or self._down)

    def _has_ahead(self, direction: str) -> bool:
        here = self.floor
        if direction == 'up':
            return any(f > here for f in self.pending())
        return any(f < here for f in self.pending())

    def _nearest_target(self) -> int:
        here = self.floor
        return min(
            self.pending(),
            key=lambda f: (abs(f - here), 0 if f > here else 1),
        )

    def _settle_direction(self) -> None:
        if not self._any_request():
            self.direction = None

    def _step_idle(self) -> str:
        here = self.floor
        if here in self._cabin or here in self._up or here in self._down:
            self._cabin.discard(here)
            self._up.discard(here)
            self._down.discard(here)
            return 'open'
        target = self._nearest_target()
        if target > here:
            self.direction = 'up'
            self.floor = here + 1
            return 'up'
        self.direction = 'down'
        self.floor = here - 1
        return 'down'

    def _step_moving(self, direction: str) -> str:
        here = self.floor
        same = self._up if direction == 'up' else self._down
        if here in self._cabin or here in same:
            self._cabin.discard(here)
            same.discard(here)
            self._settle_direction()
            return 'open'
        if self._has_ahead(direction):
            self.floor = here + 1 if direction == 'up' else here - 1
            return direction
        reverse = 'down' if direction == 'up' else 'up'
        opposite = self._down if reverse == 'down' else self._up
        self.direction = reverse
        if here in opposite:
            opposite.discard(here)
            self._settle_direction()
            return 'open'
        self.floor = here + 1 if reverse == 'up' else here - 1
        return reverse

    def step(self) -> str:
        if not self._any_request():
            self.direction = None
            return 'idle'
        if self.direction is None:
            return self._step_idle()
        return self._step_moving(self.direction)

    def run(self) -> list[int]:
        opened: list[int] = []
        while True:
            action = self.step()
            if action == 'idle':
                return opened
            if action == 'open':
                opened.append(self.floor)
