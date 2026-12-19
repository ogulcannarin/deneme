class Bracket:
    '''Single-elimination knockout draw with seeded byes and a result history.'''

    def __init__(self, players: list[str]) -> None:
        names = list(players)
        if len(names) < 2:
            raise ValueError('a bracket needs at least 2 players')
        if len(set(names)) != len(names):
            raise ValueError('duplicate player names')
        size = 1
        while size < len(names):
            size *= 2
        seeds = [1]
        while len(seeds) < size:
            m = len(seeds)
            expanded: list[int] = []
            for s in seeds:
                expanded.append(s)
                expanded.append(2 * m + 1 - s)
            seeds = expanded
        self._players: list[str] = names
        self._known: frozenset[str] = frozenset(names)
        self._size = size
        self._rounds = size.bit_length() - 1
        self._pairs: list[tuple[int, int]] = [
            (seeds[i], seeds[i + 1]) for i in range(0, size, 2)
        ]
        self._history: list[tuple[str, str]] = []

    def _name(self, seed: int) -> str | None:
        if seed <= len(self._players):
            return self._players[seed - 1]
        return None

    def _grid(self) -> list[list[tuple[str | None, str | None, str | None]]]:
        results: dict[frozenset[str], str] = {}
        for winner, loser in self._history:
            results[frozenset((winner, loser))] = winner
        first: list[tuple[str | None, str | None, str | None]] = []
        for sa, sb in self._pairs:
            a = self._name(sa)
            b = self._name(sb)
            if a is not None and b is not None:
                w = results.get(frozenset((a, b)))
            else:
                w = a if a is not None else b
            first.append((a, b, w))
        grid = [first]
        for _ in range(1, self._rounds):
            prev = grid[-1]
            row: list[tuple[str | None, str | None, str | None]] = []
            for i in range(0, len(prev), 2):
                a = prev[i][2]
                b = prev[i + 1][2]
                w = None
                if a is not None and b is not None:
                    w = results.get(frozenset((a, b)))
                row.append((a, b, w))
            grid.append(row)
        return grid

    def rounds(self) -> int:
        return self._rounds

    def matches(self, round_no: int) -> list[tuple[str | None, str | None]]:
        if (
            isinstance(round_no, bool)
            or not isinstance(round_no, int)
            or not 1 <= round_no <= self._rounds
        ):
            raise ValueError('round number out of range')
        rows = self._grid()[round_no - 1]
        if round_no == 1:
            return [(a, b) for a, b, _ in rows if a is not None and b is not None]
        return [(a, b) for a, b, _ in rows]

    def report(self, winner: str, loser: str) -> None:
        if not isinstance(winner, str) or not isinstance(loser, str):
            raise ValueError('player names must be strings')
        if winner == loser:
            raise ValueError('a player cannot play against themselves')
        if winner not in self._known or loser not in self._known:
            raise ValueError('unknown player name')
        pair = {winner, loser}
        for row in self._grid():
            for a, b, w in row:
                if a is not None and b is not None and w is None and {a, b} == pair:
                    self._history.append((winner, loser))
                    return
        raise ValueError('players are not paired in an open match')

    def undo(self) -> None:
        if not self._history:
            raise ValueError('nothing to undo')
        self._history.pop()

    def lost_in(self, player: str) -> int | None:
        if player not in self._known:
            raise KeyError(player)
        for round_no, row in enumerate(self._grid(), start=1):
            for a, b, w in row:
                if w is not None and w != player and player in (a, b):
                    return round_no
        return None

    def champion(self) -> str | None:
        return self._grid()[-1][0][2]
