from flight_board import Board
from flight_legs import Leg, clock


def find_trip(
    board: Board,
    origin: str,
    dest: str,
    ready_at: int,
    min_connection: int,
) -> list[Leg] | None:
    if origin == dest:
        return []
    if min_connection < 0:
        raise ValueError('min_connection must be non-negative')

    memo: dict[tuple[str, int], tuple[int, list[Leg]] | None] = {}

    def best_from(airport: str, time: int) -> tuple[int, list[Leg]] | None:
        if airport == dest:
            return time, []
        key = (airport, time)
        if key in memo:
            return memo[key]
        best: tuple[int, list[Leg]] | None = None
        for leg in board.departures(airport, time + min_connection):
            sub = best_from(leg.dest, leg.arrive)
            if sub is None:
                continue
            arrival = sub[0]
            path = [leg] + sub[1]
            if best is None or (arrival, len(path)) < (best[0], len(best[1])):
                best = (arrival, path)
        memo[key] = best
        return best

    best_path: list[Leg] | None = None
    best_key: tuple[int, int, int] | None = None
    for leg in board.departures(origin, ready_at):
        sub = best_from(leg.dest, leg.arrive)
        if sub is None:
            continue
        path = [leg] + sub[1]
        key = (sub[0], len(path), -leg.depart)
        if best_key is None or key < best_key:
            best_key = key
            best_path = path
    return best_path


def describe(trip: list[Leg]) -> str:
    lines: list[str] = []
    previous: Leg | None = None
    for leg in trip:
        if previous is not None:
            gap = leg.depart - previous.arrive
            lines.append(f'  wait {gap} min at {leg.origin}')
        lines.append(
            f'{leg.number} {leg.origin} {clock(leg.depart)} -> {leg.dest} {clock(leg.arrive)}'
        )
        previous = leg
    return '\n'.join(lines)
