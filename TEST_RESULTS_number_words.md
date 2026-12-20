# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `number_words_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts9dc92941d3f3).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestNumberWords > 0 is written as sıfır | passed |
| TestNumberWords > 1 is written as bir | passed |
| TestNumberWords > 10 is written as on | passed |
| TestNumberWords > 100 is written as yüz without bir | passed |
| TestNumberWords > 1000 is written as bin without leading bir | passed |
| TestNumberWords > 1000000 is written as bir milyon | passed |
| TestNumberWords > 1000000000 is written as bir milyar | passed |
| TestNumberWords > 1000001 is written as bir milyon bir | passed |
| TestNumberWords > 1001 is written as bin bir | passed |
| TestNumberWords > 101 is written as yüz bir | passed |
| TestNumberWords > 1250 is written as bin iki yüz elli | passed |
| TestNumberWords > 19 is written as on dokuz | passed |
| TestNumberWords > 20 is written as yirmi | passed |
| TestNumberWords > 200 is written as iki yüz | passed |
| TestNumberWords > 2000 is written as iki bin | passed |
| TestNumberWords > 2500000003 is written as iki milyar beş yüz milyon üç | passed |
| TestNumberWords > 99 is written as doksan dokuz | passed |
| TestNumberWords > 999 is written as dokuz yüz doksan dokuz | passed |
| TestNumberWords > 999999 is written as dokuz yüz doksan dokuz bin dokuz yüz doksan dokuz | passed |
| TestNumberWords > 999999999 is written in full with milyon and bin groups | passed |
| TestNumberWords > the result has single spaces and no leading or trailing space | passed |
