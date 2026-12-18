from typing import Optional

_TURKISH_ORDER = 'abcçdefgğhıijklmnoöprsştuüvyz'


def _turkish_key(name: str) -> tuple[int, ...]:
    text = name.replace('I', 'ı').replace('İ', 'i').lower()
    base = len(_TURKISH_ORDER)
    parts: list[int] = []
    for ch in text:
        if ch in _TURKISH_ORDER:
            parts.append(_TURKISH_ORDER.index(ch))
        else:
            parts.append(base + ord(ch))
    return tuple(parts)


def _letter(scored: int, conceded: int) -> str:
    if scored > conceded:
        return 'W'
    if scored == conceded:
        return 'D'
    return 'L'


def _apply_result(row: dict[str, int], scored: int, conceded: int) -> None:
    row['played'] += 1
    row['gf'] += scored
    row['ga'] += conceded
    if scored > conceded:
        row['won'] += 1
        row['points'] += 3
    elif scored == conceded:
        row['drawn'] += 1
        row['points'] += 1
    else:
        row['lost'] += 1


def _primary_key(row: dict[str, int]) -> tuple[int, int, int]:
    return (row['points'], row['gf'] - row['ga'], row['gf'])


class League:
    def __init__(self, teams: list[str]) -> None:
        team_list = list(teams)
        known: set[str] = set()
        for team in team_list:
            if team in known:
                raise ValueError(f'duplicate team: {team}')
            known.add(team)
        self._teams: list[str] = team_list
        self._known: set[str] = known
        self._matches: list[tuple[str, str, int, int]] = []
        self._pairs: set[tuple[str, str]] = set()

    def record(self, home: str, away: str, home_goals: int, away_goals: int) -> None:
        if home not in self._known:
            raise KeyError(f'unknown team: {home}')
        if away not in self._known:
            raise KeyError(f'unknown team: {away}')
        if home == away:
            raise ValueError('a team cannot play itself')
        if home_goals < 0 or away_goals < 0:
            raise ValueError('goals cannot be negative')
        if (home, away) in self._pairs:
            raise ValueError(f'match already recorded: {home} vs {away}')
        self._matches.append((home, away, home_goals, away_goals))
        self._pairs.add((home, away))

    def _compute(self) -> dict[str, dict[str, int]]:
        rows: dict[str, dict[str, int]] = {}
        for team in self._teams:
            rows[team] = {
                'played': 0,
                'won': 0,
                'drawn': 0,
                'lost': 0,
                'gf': 0,
                'ga': 0,
                'points': 0,
            }
        for home, away, home_goals, away_goals in self._matches:
            _apply_result(rows[home], home_goals, away_goals)
            _apply_result(rows[away], away_goals, home_goals)
        return rows

    def _head_to_head(self, group: list[str]) -> dict[str, int]:
        members = set(group)
        points: dict[str, int] = {team: 0 for team in group}
        for home, away, home_goals, away_goals in self._matches:
            if home in members and away in members:
                if home_goals > away_goals:
                    points[home] += 3
                elif home_goals < away_goals:
                    points[away] += 3
                else:
                    points[home] += 1
                    points[away] += 1
        return points

    def standings(self) -> list[dict]:
        rows = self._compute()
        order = sorted(
            self._teams,
            key=lambda team: tuple(-value for value in _primary_key(rows[team])),
        )
        result: list[str] = []
        index = 0
        while index < len(order):
            key = _primary_key(rows[order[index]])
            end = index + 1
            while end < len(order) and _primary_key(rows[order[end]]) == key:
                end += 1
            group = order[index:end]
            if len(group) > 1:
                h2h = self._head_to_head(group)
                group = sorted(
                    group,
                    key=lambda team: (-h2h[team], _turkish_key(team), team),
                )
            result.extend(group)
            index = end

        table: list[dict] = []
        for team in result:
            row = rows[team]
            table.append(
                {
                    'team': team,
                    'played': row['played'],
                    'won': row['won'],
                    'drawn': row['drawn'],
                    'lost': row['lost'],
                    'gf': row['gf'],
                    'ga': row['ga'],
                    'points': row['points'],
                }
            )
        return table

    def form(self, team: str, n: int = 5) -> str:
        if team not in self._known:
            raise KeyError(f'unknown team: {team}')
        results: list[str] = []
        for home, away, home_goals, away_goals in self._matches:
            if home == team:
                results.append(_letter(home_goals, away_goals))
            elif away == team:
                results.append(_letter(away_goals, home_goals))
        if n <= 0:
            return ''
        return ''.join(results[-n:])
