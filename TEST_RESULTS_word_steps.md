# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `word_steps_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts91e42eb2b1c0).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 33 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestCountSolutions > CountSolutions counts the two shortest chains from aa to bb as 2 | passed |
| TestCountSolutions > CountSolutions from a word to itself is 1 | passed |
| TestCountSolutions > CountSolutions is 1 when there is one shortest chain from cat to dog | passed |
| TestCountSolutions > CountSolutions on the example from cold to warm is 5 | passed |
| TestCountSolutions > CountSolutions on the three-letter grid from aaa to zzd is 6 | passed |
| TestCountSolutions > CountSolutions returns ErrNoPath when no chain exists | passed |
| TestCountSolutions > CountSolutions with an unknown start or end word returns ErrWord | passed |
| TestHardest > Hardest breaks ties by the alphabetically smallest word: ab 1 | passed |
| TestHardest > Hardest from an isolated word returns that word with 0 steps | passed |
| TestHardest > Hardest from an unknown word returns ErrWord | passed |
| TestHardest > Hardest from cold in the example returns warm with 4 steps | passed |
| TestHardest > Hardest ignores words of another length: from a gives b with 1 step | passed |
| TestHardest > Hardest on a path graph returns the far end with its step count: cc 4 | passed |
| TestNewPuzzle > Duplicate dictionary words count once: CountSolutions from aa to bb with aa listed twice still gives 2 | passed |
| TestNewPuzzle > NewPuzzle accepts the example dictionary without error | passed |
| TestNewPuzzle > NewPuzzle accepts the letters a and z and words of different lengths | passed |
| TestNewPuzzle > NewPuzzle rejects a non-ASCII letter with ErrWord | passed |
| TestNewPuzzle > NewPuzzle rejects a word containing a digit with ErrWord | passed |
| TestNewPuzzle > NewPuzzle rejects a word containing a space with ErrWord | passed |
| TestNewPuzzle > NewPuzzle rejects a word containing an upper-case letter with ErrWord | passed |
| TestNewPuzzle > NewPuzzle rejects an empty word with ErrWord | passed |
| TestNewPuzzle > NewPuzzle rejects the characters just below a and just above z with ErrWord | passed |
| TestSolve > Solve breaks ties by the second word: aa ab bb rather than aa ba bb | passed |
| TestSolve > Solve from a one-letter word to another returns both ends: a z | passed |
| TestSolve > Solve from a word to itself returns the one-word chain | passed |
| TestSolve > Solve on the three-letter grid dictionary from aaa to zzd returns aaa aad azd zzd | passed |
| TestSolve > Solve prefers a shorter chain over a longer one: aa ac cc | passed |
| TestSolve > Solve returns ErrNoPath when the two words are not connected | passed |
| TestSolve > Solve returns ErrNoPath when the words have different lengths | passed |
| TestSolve > Solve returns only dictionary words with one-letter steps: cat cot cog dog | passed |
| TestSolve > Solve returns the example chain cold cord card ward warm | passed |
| TestSolve > Solve with an unknown end word returns ErrWord | passed |
| TestSolve > Solve with an unknown start word returns ErrWord | passed |
