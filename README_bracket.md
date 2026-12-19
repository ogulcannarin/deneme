# bracket

A stdlib-only Python module for keeping a single-elimination knockout draw.

## Usage

```python
from bracket import Bracket

b = Bracket(['A', 'B', 'C', 'D', 'E'])
b.rounds()           # 3
b.matches(1)         # [('D', 'E')]
b.report('D', 'E')
b.matches(2)         # [('A', 'D'), ('B', 'C')]
b.lost_in('E')       # 1
b.undo()
```

## Rules

- Players are given in seed order, best first. Names are compared exactly and are case-sensitive.
- The draw size is the smallest power of two that fits all players. Seeds are placed by the standard doubling rule.
- Empty places produce byes. A bye player advances directly to round 2 and is not listed in round 1.
- `report(winner, loser)` records a result for an open match between the two players.
- `undo()` takes back the most recent recorded result. Byes are never results.
- `lost_in(player)` returns the round of elimination, or `None` while the player is still in.
- `champion()` returns the winner of the final, or `None` until it is decided.

## Errors

- `ValueError`: fewer than 2 players, duplicate names, invalid round number, invalid report, nothing to undo.
- `KeyError`: unknown player name in `lost_in`.
