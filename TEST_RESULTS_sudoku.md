# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `sudoku_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts974b04af0943).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCandidates > Candidates excludes digits already in the row, column or box of the cell | passed |
| TestCandidates > Candidates of an empty cell in an empty grid are 1 to 9 in ascending order | passed |
| TestCandidates > Candidates of the example cell at row 0 and column 2 are 1 2 and 4 | passed |
| TestCandidates > Candidates returns an empty slice for a filled cell | passed |
| TestParse > Parse accepts both dot and zero as an empty cell with value 0 | passed |
| TestParse > Parse accepts digits 1 and 9 as cell values 1 and 9 | passed |
| TestParse > Parse ignores spaces tabs and newlines between the 81 characters | passed |
| TestParse > Parse reads 81 characters row by row from left to right into the grid | passed |
| TestParse > Parse returns ErrFormat for 80 characters | passed |
| TestParse > Parse returns ErrFormat for 82 characters | passed |
| TestParse > Parse returns ErrFormat for a letter in the puzzle text | passed |
| TestParse > Parse returns ErrFormat for an empty input | passed |
| TestSolve > Solve does not change the grid it is given | passed |
| TestSolve > Solve returns ErrMultiple for the empty grid | passed |
| TestSolve > Solve returns ErrUnsolvable for a grid with a repeated digit in a row | passed |
| TestSolve > Solve returns ErrUnsolvable for a valid grid where an empty cell has no candidate | passed |
| TestSolve > Solve returns the complete grid that keeps every given digit of the example | passed |
| TestSolve > Solve returns the example solution whose first row is 534678912 | passed |
| TestSolve > Solve solves a hard puzzle whose first row is 812753649 | passed |
| TestString > String of a parsed puzzle reproduces the puzzle text | passed |
| TestString > String shows 9 rows of 9 characters with dots for empty cells and no trailing newline | passed |
| TestValid > Valid accepts the digit 9 and the empty value 0 in a cell | passed |
| TestValid > Valid is false when a 3x3 box repeats a digit | passed |
| TestValid > Valid is false when a cell holds the value 10 or -1 | passed |
| TestValid > Valid is false when a column repeats a digit | passed |
| TestValid > Valid is false when a row repeats a digit | passed |
| TestValid > Valid is true for the empty grid | passed |
| TestValid > Valid is true for the example puzzle | passed |
