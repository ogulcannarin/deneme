# tennis_match

A standard-library Python model of a point-by-point tennis match.

## Usage

```python
from tennis_match import TennisMatch, MatchOver

match = TennisMatch('Ali', 'Veli', best_of=3)
match.point('Ali')
print(match.game_score())  # ('15', '0')
print(match.sets())        # [(0, 0)]
print(match.server())      # 'Ali'
```

## API

- `TennisMatch(player_a, player_b, best_of=3)`: `best_of` must be 3 or 5; names must be distinct non-empty strings. Otherwise `ValueError` is raised.
- `point(player)`: records a point for the named player. Unknown names raise `ValueError`; a finished match raises `MatchOver`.
- `game_score()`: returns `(A, B)` as `'0'`, `'15'`, `'30'`, `'40'`, `'Ad'`, or raw tie-break counts. Returns `('0', '0')` after the match ends.
- `sets()`: completed set scores plus the current set while the match runs. Tie-break sets are recorded as `(7, 6)` or `(6, 7)`.
- `server()`: the player serving the next point; raises `MatchOver` after the match ends.
- `winner()`: the winning player's name, or `None` while the match is in progress.

## Rules

- A set is won at 6 games with a 2-game margin. At 6-6 a tie-break is played to 7 points with a 2-point margin.
- Serving alternates every game. In a tie-break, the server changes every two points. The first game of the next set is served by the player who did not serve the first tie-break point.
- Player names are matched exactly (case-sensitive).
