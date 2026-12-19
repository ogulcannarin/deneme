"""Point-by-point tennis match state machine (standard library only)."""

from __future__ import annotations


class MatchOver(Exception):
    """Raised when a point or serve is requested after the match has ended."""


_GAME_LABELS: tuple[str, ...] = ('0', '15', '30', '40')


class TennisMatch:
    def __init__(self, player_a: str, player_b: str, best_of: int = 3) -> None:
        if isinstance(best_of, bool) or not isinstance(best_of, int) or best_of not in (3, 5):
            raise ValueError(f'best_of must be 3 or 5, got {best_of!r}')
        if not isinstance(player_a, str) or not isinstance(player_b, str):
            raise ValueError('player names must be strings')
        if not player_a or not player_b:
            raise ValueError('player names must be non-empty')
        if player_a == player_b:
            raise ValueError('player names must be different')
        self._players: tuple[str, str] = (player_a, player_b)
        self._sets_needed: int = best_of // 2 + 1
        self._sets_won: list[int] = [0, 0]
        self._completed: list[tuple[int, int]] = []
        self._games: list[int] = [0, 0]
        self._points: list[int] = [0, 0]
        self._in_tiebreak: bool = False
        self._tiebreak_first: int = 0
        self._game_server: int = 0
        self._winner: str | None = None

    def _index(self, player: str) -> int:
        if player == self._players[0]:
            return 0
        if player == self._players[1]:
            return 1
        raise ValueError(f'unknown player: {player!r}')

    def point(self, player: str) -> None:
        idx = self._index(player)
        if self._winner is not None:
            raise MatchOver('the match is already over')
        if self._in_tiebreak:
            self._tiebreak_point(idx)
        else:
            self._game_point(idx)

    def _game_point(self, idx: int) -> None:
        self._points[idx] += 1
        pa, pb = self._points
        if max(pa, pb) >= 4 and abs(pa - pb) >= 2:
            self._games[idx] += 1
            self._points = [0, 0]
            self._game_server = 1 - self._game_server
            self._after_game()

    def _after_game(self) -> None:
        ga, gb = self._games
        if ga == 6 and gb == 6:
            self._in_tiebreak = True
            self._tiebreak_first = self._game_server
            self._points = [0, 0]
        elif max(ga, gb) >= 6 and abs(ga - gb) >= 2:
            winner_idx = 0 if ga > gb else 1
            self._finish_set((ga, gb), winner_idx)

    def _tiebreak_point(self, idx: int) -> None:
        self._points[idx] += 1
        pa, pb = self._points
        if max(pa, pb) >= 7 and abs(pa - pb) >= 2:
            winner_idx = 0 if pa > pb else 1
            record = (7, 6) if winner_idx == 0 else (6, 7)
            self._game_server = 1 - self._tiebreak_first
            self._finish_set(record, winner_idx)

    def _finish_set(self, record: tuple[int, int], winner_idx: int) -> None:
        self._completed.append(record)
        self._sets_won[winner_idx] += 1
        self._games = [0, 0]
        self._points = [0, 0]
        self._in_tiebreak = False
        if self._sets_won[winner_idx] >= self._sets_needed:
            self._winner = self._players[winner_idx]

    def game_score(self) -> tuple[str, str]:
        if self._winner is not None:
            return ('0', '0')
        pa, pb = self._points
        if self._in_tiebreak:
            return (str(pa), str(pb))
        if pa >= 3 and pb >= 3:
            if pa == pb:
                return ('40', '40')
            if pa > pb:
                return ('Ad', '40')
            return ('40', 'Ad')
        return (_GAME_LABELS[min(pa, 3)], _GAME_LABELS[min(pb, 3)])

    def sets(self) -> list[tuple[int, int]]:
        result = list(self._completed)
        if self._winner is None:
            result.append((self._games[0], self._games[1]))
        return result

    def server(self) -> str:
        if self._winner is not None:
            raise MatchOver('the match is already over')
        if self._in_tiebreak:
            total = self._points[0] + self._points[1]
            first = self._tiebreak_first
            if ((total + 1) // 2) % 2 == 0:
                idx = first
            else:
                idx = 1 - first
        else:
            idx = self._game_server
        return self._players[idx]

    def winner(self) -> str | None:
        return self._winner
