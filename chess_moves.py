from __future__ import annotations

from typing import List, Optional, Sequence

from chess_board import Position, index_to_square, square_to_index

KNIGHT_STEPS = ((1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2))
KING_STEPS = ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
ROOK_STEPS = ((1, 0), (-1, 0), (0, 1), (0, -1))
BISHOP_STEPS = ((1, 1), (1, -1), (-1, 1), (-1, -1))
PROMOTION_PIECES = 'qrbn'
ROOK_CASTLE_MOVES = {6: (7, 5), 2: (0, 3), 62: (63, 61), 58: (56, 59)}
CORNER_RIGHTS = {0: 'Q', 7: 'K', 56: 'q', 63: 'k'}


def color_of(piece: str) -> str:
    return 'w' if piece.isupper() else 'b'


def opponent(side: str) -> str:
    return 'b' if side == 'w' else 'w'


def king_index(board: Sequence[Optional[str]], side: str) -> Optional[int]:
    letter = 'K' if side == 'w' else 'k'
    for index, piece in enumerate(board):
        if piece == letter:
            return index
    return None


def _ray_hit(board: Sequence[Optional[str]], file_i: int, rank_i: int, df: int, dr: int, kinds: tuple, sliding: bool) -> bool:
    f = file_i + df
    r = rank_i + dr
    while 0 <= f < 8 and 0 <= r < 8:
        piece = board[r * 8 + f]
        if piece is not None:
            return piece in kinds
        if not sliding:
            return False
        f += df
        r += dr
    return False


def is_attacked(board: Sequence[Optional[str]], index: int, by: str) -> bool:
    file_i = index % 8
    rank_i = index // 8
    if by == 'w':
        pawn, knight, king, bishop, rook, queen = 'P', 'N', 'K', 'B', 'R', 'Q'
        pawn_dr = -1
    else:
        pawn, knight, king, bishop, rook, queen = 'p', 'n', 'k', 'b', 'r', 'q'
        pawn_dr = 1
    for df in (-1, 1):
        if _ray_hit(board, file_i, rank_i, df, pawn_dr, (pawn,), False):
            return True
    for df, dr in KNIGHT_STEPS:
        if _ray_hit(board, file_i, rank_i, df, dr, (knight,), False):
            return True
    for df, dr in KING_STEPS:
        if _ray_hit(board, file_i, rank_i, df, dr, (king,), False):
            return True
    for df, dr in ROOK_STEPS:
        if _ray_hit(board, file_i, rank_i, df, dr, (rook, queen), True):
            return True
    for df, dr in BISHOP_STEPS:
        if _ray_hit(board, file_i, rank_i, df, dr, (bishop, queen), True):
            return True
    return False


def _step_moves(board: Sequence[Optional[str]], index: int, side: str, steps: tuple, moves: List[str]) -> None:
    file_i = index % 8
    rank_i = index // 8
    origin = index_to_square(index)
    for df, dr in steps:
        f = file_i + df
        r = rank_i + dr
        if 0 <= f < 8 and 0 <= r < 8:
            target = r * 8 + f
            piece = board[target]
            if piece is None or color_of(piece) != side:
                moves.append(origin + index_to_square(target))


def _slide_moves(board: Sequence[Optional[str]], index: int, side: str, steps: tuple, moves: List[str]) -> None:
    file_i = index % 8
    rank_i = index // 8
    origin = index_to_square(index)
    for df, dr in steps:
        f = file_i + df
        r = rank_i + dr
        while 0 <= f < 8 and 0 <= r < 8:
            target = r * 8 + f
            piece = board[target]
            if piece is None:
                moves.append(origin + index_to_square(target))
            else:
                if color_of(piece) != side:
                    moves.append(origin + index_to_square(target))
                break
            f += df
            r += dr


def _add_pawn_move(origin: str, target_sq: str, rank_i: int, side: str, moves: List[str]) -> None:
    last_rank = 7 if side == 'w' else 0
    if rank_i == last_rank:
        for letter in PROMOTION_PIECES:
            moves.append(origin + target_sq + letter)
    else:
        moves.append(origin + target_sq)


def _pawn_moves(position: Position, index: int, moves: List[str]) -> None:
    board = position.board
    side = position.side
    step = 1 if side == 'w' else -1
    start_rank = 1 if side == 'w' else 6
    file_i = index % 8
    rank_i = index // 8
    origin = index_to_square(index)
    next_rank = rank_i + step
    if not 0 <= next_rank < 8:
        return
    one_ahead = next_rank * 8 + file_i
    if board[one_ahead] is None:
        _add_pawn_move(origin, index_to_square(one_ahead), next_rank, side, moves)
        if rank_i == start_rank:
            two_ahead = (rank_i + 2 * step) * 8 + file_i
            if board[two_ahead] is None:
                moves.append(origin + index_to_square(two_ahead))
    for df in (-1, 1):
        f = file_i + df
        if not 0 <= f < 8:
            continue
        target = next_rank * 8 + f
        target_sq = index_to_square(target)
        piece = board[target]
        capture = piece is not None and color_of(piece) != side
        en_passant = piece is None and position.en_passant == target_sq
        if capture or en_passant:
            _add_pawn_move(origin, target_sq, next_rank, side, moves)


def _clear(board: Sequence[Optional[str]], squares: tuple) -> bool:
    return all(board[s] is None for s in squares)


def _any_attacked(board: Sequence[Optional[str]], squares: tuple, by: str) -> bool:
    return any(is_attacked(board, s, by) for s in squares)


def _castling_moves(position: Position, index: int, moves: List[str]) -> None:
    rights = position.castling
    if rights == '-':
        return
    board = position.board
    side = position.side
    enemy = opponent(side)
    if side == 'w':
        if index != 4:
            return
        if 'K' in rights and board[7] == 'R' and _clear(board, (5, 6)) and not _any_attacked(board, (4, 5, 6), enemy):
            moves.append('e1g1')
        if 'Q' in rights and board[0] == 'R' and _clear(board, (1, 2, 3)) and not _any_attacked(board, (4, 3, 2), enemy):
            moves.append('e1c1')
    else:
        if index != 60:
            return
        if 'k' in rights and board[63] == 'r' and _clear(board, (61, 62)) and not _any_attacked(board, (60, 61, 62), enemy):
            moves.append('e8g8')
        if 'q' in rights and board[56] == 'r' and _clear(board, (57, 58, 59)) and not _any_attacked(board, (60, 59, 58), enemy):
            moves.append('e8c8')


def _pseudo_moves(position: Position) -> List[str]:
    board = position.board
    side = position.side
    moves: List[str] = []
    for index in range(64):
        piece = board[index]
        if piece is None or color_of(piece) != side:
            continue
        kind = piece.lower()
        if kind == 'p':
            _pawn_moves(position, index, moves)
        elif kind == 'n':
            _step_moves(board, index, side, KNIGHT_STEPS, moves)
        elif kind == 'k':
            _step_moves(board, index, side, KING_STEPS, moves)
            _castling_moves(position, index, moves)
        elif kind == 'b':
            _slide_moves(board, index, side, BISHOP_STEPS, moves)
        elif kind == 'r':
            _slide_moves(board, index, side, ROOK_STEPS, moves)
        elif kind == 'q':
            _slide_moves(board, index, side, ROOK_STEPS, moves)
            _slide_moves(board, index, side, BISHOP_STEPS, moves)
    return moves


def make_move(position: Position, move: str) -> Position:
    board = list(position.board)
    origin = square_to_index(move[:2])
    target = square_to_index(move[2:4])
    side = position.side
    piece = board[origin]
    if piece is None:
        raise ValueError('no piece on ' + move[:2])
    kind = piece.lower()
    captured = board[target]
    en_passant_capture = False
    if kind == 'p' and origin % 8 != target % 8 and captured is None:
        board[(origin // 8) * 8 + target % 8] = None
        en_passant_capture = True
    if kind == 'k' and abs(origin % 8 - target % 8) == 2:
        rook_from, rook_to = ROOK_CASTLE_MOVES[target]
        board[rook_to] = board[rook_from]
        board[rook_from] = None
    board[origin] = None
    if len(move) == 5:
        promoted = move[4]
        board[target] = promoted.upper() if side == 'w' else promoted
    else:
        board[target] = piece
    removed = ''
    if kind == 'k':
        removed = 'KQ' if side == 'w' else 'kq'
    for square in (origin, target):
        if square in CORNER_RIGHTS:
            removed += CORNER_RIGHTS[square]
    rights = '' if position.castling == '-' else position.castling
    castling = ''.join(c for c in 'KQkq' if c in rights and c not in removed) or '-'
    en_passant = None
    if kind == 'p' and abs(target - origin) == 16:
        en_passant = index_to_square((origin + target) // 2)
    reset_clock = kind == 'p' or captured is not None or en_passant_capture
    halfmove = 0 if reset_clock else position.halfmove + 1
    fullmove = position.fullmove + 1 if side == 'b' else position.fullmove
    return Position(
        board=tuple(board),
        side=opponent(side),
        castling=castling,
        en_passant=en_passant,
        halfmove=halfmove,
        fullmove=fullmove,
    )


def legal_moves(position: Position) -> List[str]:
    side = position.side
    result: List[str] = []
    for move in _pseudo_moves(position):
        child = make_move(position, move)
        king = king_index(child.board, side)
        if king is None or not is_attacked(child.board, king, child.side):
            result.append(move)
    result.sort()
    return result


def is_check(position: Position) -> bool:
    king = king_index(position.board, position.side)
    if king is None:
        return False
    return is_attacked(position.board, king, opponent(position.side))


def apply_move(position: Position, move: str) -> Position:
    if not isinstance(move, str) or move not in legal_moves(position):
        raise ValueError('illegal move: ' + repr(move))
    return make_move(position, move)


def count_positions(position: Position, depth: int) -> int:
    if depth < 0:
        raise ValueError('depth must not be negative')
    if depth == 0:
        return 1
    moves = legal_moves(position)
    if depth == 1:
        return len(moves)
    return sum(count_positions(make_move(position, move), depth - 1) for move in moves)
