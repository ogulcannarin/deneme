# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `sea_battle_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts337378d6fb57).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestAfloat > Afloat is empty when every ship is sunk | passed |
| TestAfloat > Afloat lists unsunk ships in placing order | passed |
| TestCells > Fire with an invalid cell name after Start is ErrCell | passed |
| TestCells > cell names A1 and J10 are valid corner cells | passed |
| TestCells > lower-case, leading-zero, out-of-range and empty cell names are ErrCell | passed |
| TestErrors > the four error values are distinct, match themselves with errors.Is, and Start without a ship is ErrPhase | passed |
| TestFire > a hit that does not sink the ship reports Hit true and no sunk name | passed |
| TestFire > a miss reports Hit false, no sunk ship and not won | passed |
| TestFire > shooting again at a missed or hit cell is ErrRepeat | passed |
| TestFire > the shot that sinks a ship reports its name as Sunk | passed |
| TestFire > the shot that sinks the last ship also reports Won | passed |
| TestPhase > Fire after the game is won is ErrPhase, even with an invalid cell name | passed |
| TestPhase > Fire before Start is ErrPhase and changes nothing | passed |
| TestPhase > Fire with an invalid cell name before Start is ErrPhase | passed |
| TestPhase > Place after Start is ErrPhase | passed |
| TestPhase > Place after Start with invalid arguments is still ErrPhase | passed |
| TestPhase > Start without any ship is ErrPhase and placing stays open | passed |
| TestPhase > a second Start is ErrPhase | passed |
| TestPlace > a failed placement leaves nothing placed and its name stays free | passed |
| TestPlace > a ship ending exactly on the last row or column is accepted | passed |
| TestPlace > a ship name already used is ErrPlacement | passed |
| TestPlace > a ship overlapping another ship is ErrPlacement | passed |
| TestPlace > a ship placed horizontally runs to the right from its top-left cell | passed |
| TestPlace > a ship placed vertically runs downwards from its top-left cell | passed |
| TestPlace > a ship that would leave the board is ErrPlacement and nothing is placed | passed |
| TestPlace > a ship touching another ship diagonally is ErrPlacement | passed |
| TestPlace > a ship touching another ship side by side is ErrPlacement | passed |
| TestPlace > an empty ship name is ErrPlacement | passed |
| TestPlace > an invalid top-left cell with an invalid size is ErrCell, not ErrPlacement | passed |
| TestPlace > ships one empty cell apart are accepted | passed |
| TestPlace > size 0, 6 and -1 are ErrPlacement, size 1 and 5 are accepted | passed |
| TestRender > Render before any shot shows every cell as a dot | passed |
| TestRender > Render has 10 lines of 10 characters, row 1 first, joined by newlines | passed |
| TestRender > Render shows x for a hit, o for a miss and # on every cell of a sunk ship | passed |
