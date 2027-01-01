from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

FILES = 'abcdefgh'
RANKS = '12345678'
PIECES = 'PNBRQKpnbrqk'


def square_to_index(square: str) -> int:
    if not isinstance(square, str) or len(square) != 2:
        raise ValueError('invalid square: ' + repr(square))
    file_char = square[0]
    rank_char = square[1]
    if file_char not in FILES or rank_char not in RANKS:
        raise ValueError('invalid square: ' + repr(square))
    return (ord(rank_char) - ord('1')) * 8 + (ord(file_char) - ord('a'))


def index_to_square(index: int) -> str:
    return FILES[index % 8] + RANKS[index // 8]


@dataclass(frozen=True)
class Position:
    board: Tuple[Optional[str], ...]
    side: str
    castling: str
    en_passant: Optional[str]
    halfmove: int
    fullmove: int

    def piece_at(self, square: str) -> Optional[str]:
        return self.board[square_to_index(square)]
