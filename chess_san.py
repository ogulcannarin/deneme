from __future__ import annotations

from typing import List

from chess_board import Position, square_to_index
from chess_moves import is_check, legal_moves, make_move


def _disambiguation(position: Position, move: str, legal: List[str], piece: str) -> str:
    origin_sq = move[:2]
    target_sq = move[2:4]
    others = [
        other[:2]
        for other in legal
        if other[2:4] == target_sq
        and other[:2] != origin_sq
        and position.board[square_to_index(other[:2])] == piece
    ]
    if not others:
        return ''
    if all(square[0] != origin_sq[0] for square in others):
        return origin_sq[0]
    if all(square[1] != origin_sq[1] for square in others):
        return origin_sq[1]
    return origin_sq


def to_san(position: Position, move: str) -> str:
    if not isinstance(move, str) or len(move) not in (4, 5):
        raise ValueError('invalid move: ' + repr(move))
    legal = legal_moves(position)
    if move not in legal:
        raise ValueError('illegal move: ' + move)
    origin_sq = move[:2]
    target_sq = move[2:4]
    origin = square_to_index(origin_sq)
    target = square_to_index(target_sq)
    piece = position.board[origin]
    if piece is None:
        raise ValueError('no piece on ' + origin_sq)
    kind = piece.upper()
    child = make_move(position, move)
    checked = is_check(child)
    if checked and not legal_moves(child):
        suffix = '#'
    elif checked:
        suffix = '+'
    else:
        suffix = ''
    if kind == 'K' and abs(origin % 8 - target % 8) == 2:
        body = 'O-O' if target % 8 == 6 else 'O-O-O'
    elif kind == 'P':
        capture = origin % 8 != target % 8
        body = (origin_sq[0] + 'x' if capture else '') + target_sq
        if len(move) == 5:
            body += '=' + move[4].upper()
    else:
        capture = position.board[target] is not None
        disamb = _disambiguation(position, move, legal, piece)
        body = kind + disamb + ('x' if capture else '') + target_sq
    return body + suffix


def from_san(position: Position, text: str) -> str:
    if not isinstance(text, str):
        raise ValueError('SAN must be a string')
    s = text.strip().rstrip('+#!?')
    if not s:
        raise ValueError('empty SAN')
    legal = legal_moves(position)
    if s in ('O-O', '0-0', 'O-O-O', '0-0-0'):
        home_rank = '1' if position.side == 'w' else '8'
        target_file = 'g' if s in ('O-O', '0-0') else 'c'
        move = 'e' + home_rank + target_file + home_rank
        if move in legal:
            return move
        raise ValueError('castling not legal: ' + text)
    promo = ''
    if len(s) >= 2 and s[-2] == '=':
        promo_letter = s[-1].upper()
        if promo_letter not in 'QRBN':
            raise ValueError('invalid promotion: ' + text)
        promo = promo_letter.lower()
        s = s[:-2]
    if s and s[0] in 'KQRBN':
        kind = s[0]
        rest = s[1:]
    else:
        kind = 'P'
        rest = s
    rest = rest.replace('x', '')
    if len(rest) < 2:
        raise ValueError('invalid SAN: ' + text)
    target_sq = rest[-2:]
    prefix = rest[:-2]
    square_to_index(target_sq)
    if len(prefix) > 2:
        raise ValueError('invalid SAN: ' + text)
    matches: List[str] = []
    for move in legal:
        if move[2:4] != target_sq or move[4:] != promo:
            continue
        origin_sq = move[:2]
        piece = position.board[square_to_index(origin_sq)]
        if piece is None or piece.upper() != kind:
            continue
        if any(char not in origin_sq for char in prefix):
            continue
        matches.append(move)
    if len(matches) != 1:
        raise ValueError('SAN does not match exactly one legal move: ' + text)
    return matches[0]
