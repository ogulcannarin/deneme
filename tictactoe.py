from typing import Optional

SIZE = 3
MARKS = ('X', 'O')

LINES = (
    ((1, 1), (1, 2), (1, 3)),
    ((2, 1), (2, 2), (2, 3)),
    ((3, 1), (3, 2), (3, 3)),
    ((1, 1), (2, 1), (3, 1)),
    ((1, 2), (2, 2), (3, 2)),
    ((1, 3), (2, 3), (3, 3)),
    ((1, 1), (2, 2), (3, 3)),
    ((1, 3), (2, 2), (3, 1)),
)


def _check_coordinate(value: int, name: str) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or not 1 <= value <= SIZE:
        raise ValueError(f'{name} must be an integer from 1 to {SIZE}, got {value!r}')


class Board:
    def __init__(self) -> None:
        self._cells: list[list[Optional[str]]] = [[None] * SIZE for _ in range(SIZE)]

    def cell(self, row: int, column: int) -> Optional[str]:
        _check_coordinate(row, 'row')
        _check_coordinate(column, 'column')
        return self._cells[row - 1][column - 1]

    def place(self, row: int, column: int, mark: str) -> None:
        _check_coordinate(row, 'row')
        _check_coordinate(column, 'column')
        if mark not in MARKS:
            raise ValueError(f'mark must be one of {MARKS}, got {mark!r}')
        if self._cells[row - 1][column - 1] is not None:
            raise ValueError(f'cell ({row}, {column}) is already occupied')
        self._cells[row - 1][column - 1] = mark

    def is_full(self) -> bool:
        return all(value is not None for line in self._cells for value in line)


def winner(board: Board) -> Optional[str]:
    for line in LINES:
        marks = [board.cell(row, column) for row, column in line]
        first = marks[0]
        if first is not None and all(mark == first for mark in marks):
            return first
    return None


def is_draw(board: Board) -> bool:
    return board.is_full() and winner(board) is None


def render_lines(board: Board) -> list[str]:
    lines: list[str] = []
    for row in range(1, SIZE + 1):
        cells: list[str] = []
        for column in range(1, SIZE + 1):
            value = board.cell(row, column)
            cells.append('.' if value is None else value)
        lines.append(' '.join(cells))
    return lines
