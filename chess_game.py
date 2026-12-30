from __future__ import annotations

from typing import List, Optional

from chess_board import Position, square_to_index
from chess_fen import START, parse_fen, to_fen
from chess_moves import is_check, legal_moves, make_move
from chess_san import from_san, to_san

Q = chr(34)
NEWLINE = chr(10)


def _effective_en_passant(position: Position) -> Optional[str]:
    if position.en_passant is None:
        return None
    for move in legal_moves(position):
        if move[2:4] == position.en_passant:
            piece = position.board[square_to_index(move[:2])]
            if piece is not None and piece.lower() == 'p':
                return position.en_passant
    return None


def _insufficient_material(position: Position) -> bool:
    others = [(piece, index) for index, piece in enumerate(position.board) if piece is not None and piece.upper() != 'K']
    if not others:
        return True
    kinds = {piece.upper() for piece, _ in others}
    if kinds == {'B'}:
        colors = {((index % 8) + (index // 8)) % 2 for _, index in others}
        if len(colors) == 1:
            return True
    white = [piece for piece, _ in others if piece.isupper()]
    black = [piece for piece, _ in others if not piece.isupper()]
    if not white and len(black) == 1 and black[0].upper() in 'NB':
        return True
    if not black and len(white) == 1 and white[0].upper() in 'NB':
        return True
    return False


class Game:
    def __init__(self, fen: str = START) -> None:
        self._start = parse_fen(fen)
        self._positions: List[Position] = [self._start]
        self._moves: List[str] = []
        self._sans: List[str] = []

    @property
    def position(self) -> Position:
        return self._positions[-1]

    def play(self, text: str) -> str:
        if not isinstance(text, str):
            raise ValueError('move must be a string')
        if self.status() != 'active':
            raise ValueError('game is over')
        position = self._positions[-1]
        stripped = text.strip()
        legal = legal_moves(position)
        if stripped in legal:
            move = stripped
        else:
            move = from_san(position, stripped)
        san = to_san(position, move)
        self._positions.append(make_move(position, move))
        self._moves.append(move)
        self._sans.append(san)
        return san

    def undo(self) -> None:
        if not self._moves:
            raise ValueError('no move to undo')
        self._moves.pop()
        self._sans.pop()
        self._positions.pop()

    def _repetition_count(self) -> int:
        current = self._positions[-1]
        current_ep = _effective_en_passant(current)
        count = 0
        for past in self._positions:
            if (
                past.board == current.board
                and past.side == current.side
                and past.castling == current.castling
                and _effective_en_passant(past) == current_ep
            ):
                count += 1
        return count

    def status(self) -> str:
        position = self._positions[-1]
        if not legal_moves(position):
            return 'checkmate' if is_check(position) else 'stalemate'
        if _insufficient_material(position):
            return 'insufficient_material'
        if self._repetition_count() >= 5:
            return 'fivefold_repetition'
        if position.halfmove >= 150:
            return 'seventyfive_moves'
        return 'active'

    def result(self) -> str:
        status = self.status()
        if status == 'active':
            return '*'
        if status == 'checkmate':
            return '0-1' if self._positions[-1].side == 'w' else '1-0'
        return '1/2-1/2'

    def can_claim_draw(self) -> bool:
        if self.status() != 'active':
            return False
        position = self._positions[-1]
        return position.halfmove >= 100 or self._repetition_count() >= 3

    def history(self) -> List[str]:
        return list(self._sans)

    def to_pgn(self, white: str, black: str) -> str:
        result = self.result()
        lines = [
            '[White ' + Q + white + Q + ']',
            '[Black ' + Q + black + Q + ']',
            '[Result ' + Q + result + Q + ']',
        ]
        start_fen = to_fen(self._start)
        if start_fen != START:
            lines.append('[FEN ' + Q + start_fen + Q + ']')
        tokens: List[str] = []
        for index, san in enumerate(self._sans):
            before = self._positions[index]
            if before.side == 'w':
                tokens.append(str(before.fullmove) + '.')
            elif index == 0:
                tokens.append(str(before.fullmove) + '...')
            tokens.append(san)
        tokens.append(result)
        return NEWLINE.join(lines) + NEWLINE + NEWLINE + ' '.join(tokens)
