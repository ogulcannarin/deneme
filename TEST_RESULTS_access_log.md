# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `access_log_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts7b63ca0e2c01).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestParseLine > 1 January 1970 00:00:00 +0000 gives Unix 0 and 28 February 2100 to 1 March 2100 is one day apart | passed |
| TestParseLine > 29 February is accepted only in Gregorian leap years: 2000 and 2024 yes, 1900, 2023 and 2100 no | passed |
| TestParseLine > BYTES '-' gives 0 and BYTES '0' gives 0 | passed |
| TestParseLine > BYTES that are negative or not digits are rejected with ErrFormat | passed |
| TestParseLine > IDENT and USER given as '-' become empty strings; other values are kept | passed |
| TestParseLine > STATUS 099, 600, 1000 and 20a are rejected with ErrFormat | passed |
| TestParseLine > STATUS 100 and 599 are accepted and kept as given | passed |
| TestParseLine > Unix of 1 March 2000 00:00:00 +0000 is 951868800 | passed |
| TestParseLine > day 00, day 32 in January, 31 in April and 30 in February are rejected with ErrFormat | passed |
| TestParseLine > each month abbreviation Jan to Dec in exact case is accepted | passed |
| TestParseLine > hours 00 and 23 are accepted; hour 24 is rejected with ErrFormat | passed |
| TestParseLine > lines with wrong field count, missing brackets or quotes, or an empty line are rejected with ErrFormat | passed |
| TestParseLine > minutes and seconds 59 are accepted; 60 is rejected with ErrFormat | passed |
| TestParseLine > month names in other case or spelling are rejected with ErrFormat | passed |
| TestParseLine > offsets +0000 and +2359 are accepted; +2400, +0060, unsigned and 3-digit offsets are rejected | passed |
| TestParseLine > parses the example line into every Entry field | passed |
| TestParseLine > the last day of 31-day and 30-day months and of February 2023 are accepted | passed |
| TestParseLine > the offset sign is applied: 01:00:00 +0100 and 00:00:00 -0100 give Unix 0 and 3600 | passed |
| TestSummarize > Summarize Bytes is the sum of the bytes of valid lines only | passed |
| TestSummarize > Summarize Status counts valid lines by class key such as '2xx'; only occurring classes appear | passed |
| TestSummarize > Summarize Total counts all input lines and Invalid counts the rejected ones | passed |
| TestSummarize > Summarize cuts each path at the first '?' before counting hits | passed |
| TestSummarize > Summarize keeps at most topN TopPaths entries and keeps all when topN is larger | passed |
| TestSummarize > Summarize returns an empty non-nil TopPaths when topN is 0 or negative | passed |
| TestSummarize > Summarize sets First and Last to 0 and TopPaths to empty when no line is valid | passed |
| TestSummarize > Summarize sets First and Last to the smallest and largest Unix of valid lines | passed |
| TestSummarize > Summarize sorts TopPaths by hits descending, then path ascending | passed |
