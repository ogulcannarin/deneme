# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `sheet_engine.test.ts`, the acceptance suite the task owner approved before any code was written (tsbfd096c5c6f5).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 58 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| addresses > RefError instances are Error objects and RefError instances | passed |
| addresses > expandRange of A1:A1 gives only A1 | passed |
| addresses > expandRange of A1:B2 lists A1, B1, A2, B2 in that order | passed |
| addresses > expandRange of B2:A1 gives the same list as A1:B2 | passed |
| addresses > expandRange rejects a malformed or non-range text with RefError | passed |
| addresses > formatRef maps col 1 row 11 to B12 and col 0 row 0 to A1 | passed |
| addresses > formatRef maps col 25 to Z, col 26 to AA and col 701 to ZZ | passed |
| addresses > formatRef rejects a negative or non-integer col or row with RefError | passed |
| addresses > parseRef and formatRef are inverse for columns 0 to 1000 and rows 0 to 20 | passed |
| addresses > parseRef maps A1 to col 0 and Z1 to col 25 | passed |
| addresses > parseRef maps AA1 to col 26 and AB1 to col 27 | passed |
| addresses > parseRef maps B12 to col 1 and row 11, both 0-based | passed |
| addresses > parseRef rejects lower-case letters, empty text, a missing letter or digit part, and a non-integer row with  | passed |
| addresses > parseRef rejects row 0 and a row with a leading zero with RefError | passed |
| formulas > MIN and MAX over a range with no filled cells give 0 | passed |
| formulas > SUM arguments are evaluated left to right: SUM(1/0, A1) with text A1 gives #DIV0 | passed |
| formulas > SUM, MIN and MAX accept a range argument over several rows and columns | passed |
| formulas > SUM, MIN and MAX of plain numbers: =SUM(1,2,3) is 6, =MIN(4,2,8) is 2, =MAX(4,2,8) is 8 | passed |
| formulas > a cell depending on a cycle gives #CYCLE even when its own formula divides by zero | passed |
| formulas > a cell outside any cycle keeps its own error when another part of the sheet has a cycle | passed |
| formulas > a cell that depends on a cycle through a range gives #CYCLE | passed |
| formulas > a cell that refers to itself directly gives #CYCLE | passed |
| formulas > a cycle shows #CYCLE instead of a text error in the same cell, and the cells depending on it give #CYCLE | passed |
| formulas > a directly named empty cell in a formula counts as 0 | passed |
| formulas > a formula may refer to cells that hold formulas: A3 =A2*2 with A2 =A1*3+1 and A1 2 gives 14 | passed |
| formulas > a formula with a bad reference such as =A0 or =a1 reads back as #PARSE | passed |
| formulas > a left operand error is shown before the right operand: A1+1/0 with text A1 gives #VALUE and 1/0+A1 gives #DI | passed |
| formulas > a malformed formula such as =1+, =(1+2, =1 2, =SUM(), =Q or = reads back as #PARSE | passed |
| formulas > a range argument sums formula cells by their computed values | passed |
| formulas > a reference to a cell holding an error gives that same error | passed |
| formulas > an error cell inside a range makes SUM show that error | passed |
| formulas > binary minus and division are left-associative: =10-4-3 is 3 and =12/4/3 is 1 | passed |
| formulas > breaking a cycle by changing an input gives the computed values again | passed |
| formulas > clearing a referenced cell with an empty raw value makes it count as 0 again | passed |
| formulas > division by zero gives #DIV0, including division by an empty cell | passed |
| formulas > multiplication binds tighter than addition: =2+3*4 is 14 | passed |
| formulas > overwriting a referenced cell with text makes its dependants give #VALUE | passed |
| formulas > parentheses override precedence: =(2+3)*4 is 20 | passed |
| formulas > ranges skip empty cells: SUM, MIN and MAX of a range with only one number give that number | passed |
| formulas > text inside a range gives #VALUE for SUM, MIN and MAX | passed |
| formulas > text passed directly as a SUM or MIN argument gives #VALUE | passed |
| formulas > text used in arithmetic gives #VALUE: A1+1, 2*A1 and -A1 with text in A1 | passed |
| formulas > the example A1=2, A2=A1*3+1, B1=SUM(A1:A2, 10)/2 gives 9.5 for B1 | passed |
| formulas > two cells that refer to each other both give #CYCLE | passed |
| formulas > unary minus applies to the following term: =-2*3 is -6 and =-(1+1) is -2 | passed |
| formulas > values reflect the current inputs: changing A1 changes the dependent B1 on the next get | passed |
| formulas > with several errors the first one met in left-to-right order is shown in a range | passed |
| sheet values > a multi-letter address such as AA1 is stored and read like any other cell | passed |
| sheet values > a new sheet reads an empty cell as 0 | passed |
| sheet values > a numeric raw value reads back as that number, including 0 and negative values | passed |
| sheet values > a numeric raw value with surrounding spaces reads back as the trimmed number | passed |
| sheet values > a plain text raw value reads back unchanged, including its spaces | passed |
| sheet values > a raw value in exponent form such as 1e3 reads back as 1000 | passed |
| sheet values > a raw value of only spaces is stored as text and reads back as the same spaces | passed |
| sheet values > get with a bad address throws RefError | passed |
| sheet values > set replaces the previous raw value of the cell | passed |
| sheet values > set with a bad address throws RefError | passed |
| sheet values > set with an empty raw value clears the cell so it reads back as 0 | passed |
