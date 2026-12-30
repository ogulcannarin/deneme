from __future__ import annotations

from typing import List, Optional

from chess_board import PIECES, Position, square_to_index
from chess_moves import is_attacked, king_index, opponent

START = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'

CASTLING_ORDER = 'KQkq'
CASTLING_REQUIREMENTS = {
    'K': (4, 'K', 7, 'R'),
    'Q': (4, 'K', 0, 'R'),
    'k': (60, 'k', 63, 'r'),
    'q': (60, 'k', 56, 'r'),
}


def parse_fen(text: str) -> Position:
    if not isinstance(text, str):
        raise ValueError('FEN must be a string')
    fields = text.split()
    if len(fields) != 6:
        raise ValueError('FEN must have exactly six fields')
    placement, side, castling, en_passant_text, halfmove_text, fullmove_text = fields
    if side not in ('w', 'b'):
        raise ValueError('invalid side to move: ' + side)
    board = _parse_placement(placement)
    _check_kings(board)
    castling_rights = _parse_castling(castling, board)
    en_passant = _parse_en_passant(en_passant_text, side)
    halfmove = _parse_counter(halfmove_text, 0)
    fullmove = _parse_counter(fullmove_text, 1)
    waiting_king = king_index(board, opponent(side))
    if waiting_king is None:
        raise ValueError('missing king')
    if is_attacked(board, waiting_king, side):
        raise ValueError('side not to move is in check')
    return Position(
        board=tuple(board),
        side=side,
        castling=castling_rights,
        en_passant=en_passant,
        halfmove=halfmove,
        fullmove=fullmove,
    )


def _parse_placement(placement: str) -> List[Optional[str]]:
    rows = placement.split('/')
    if len(rows) != 8:
        raise ValueError('placement must have eight rows')
    board: List[Optional[str]] = [None] * 64
    for row_number, row in enumerate(rows):
        rank = 7 - row_number
        column = 0
        for char in row:
            if char in '12345678':
                column += int(char)
            elif char in PIECES:
                if column >= 8:
                    raise ValueError('row exceeds eight squares')
                board[rank * 8 + column] = char
                column += 1
            else:
                raise ValueError('invalid piece character: ' + repr(char))
            if column > 8:
                raise ValueError('row exceeds eight squares')
        if column != 8:
            raise ValueError('row must cover exactly eight squares')
        if row_number in (0, 7) and ('P' in row or 'p' in row):
            raise ValueError('pawn on first or last rank')
    return board


def _check_kings(board: List[Optional[str]]) -> None:
    for letter in ('K', 'k'):
        if sum(1 for piece in board if piece == letter) != 1:
            raise ValueError('each side needs exactly one king')


def _parse_castling(text: str, board: List[Optional[str]]) -> str:
    if text == '-':
        return '-'
    if not text or any(char not in CASTLING_ORDER for char in text):
        raise ValueError('invalid castling field: ' + text)
    positions = [CASTLING_ORDER.index(char) for char in text]
    if positions != sorted(set(positions)):
        raise ValueError('castling field must be unique and in KQkq order')
    for char in text:
        king_square, king_piece, rook_square, rook_piece = CASTLING_REQUIREMENTS[char]
        if board[king_square] != king_piece or board[rook_square] != rook_piece:
            raise ValueError('castling right without king or rook on home square')
    return text


def _parse_en_passant(text: str, side: str) -> Optional[str]:
    if text == '-':
        return None
    square_to_index(text)
    expected_rank = '6' if side == 'w' else '3'
    if text[1] != expected_rank:
        raise ValueError('en passant square on wrong rank')
    return text


def _parse_counter(text: str, minimum: int) -> int:
    if not text.isascii() or not text.isdigit():
        raise ValueError('invalid counter: ' + text)
    value = int(text)
    if value < minimum:
        raise ValueError('counter below minimum: ' + text)
    return value


def to_fen(position: Position) -> str:
    rows: List[str] = []
    for rank in range(7, -1, -1):
        text = ''
        empty = 0
        for file_i in range(8):
            piece = position.board[rank * 8 + file_i]
            if piece is None:
                empty += 1
            else:
                if empty:
                    text += str(empty)
                    empty = 0
                text += piece
        if empty:
            text += str(empty)
        rows.append(text)
    placement = '/'.join(rows)
    return ' '.join([
        placement,
        position.side,
        position.castling,
        position.en_passant or '-',
        str(position.halfmove),
        str(position.fullmove),
    ])
