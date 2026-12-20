# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `duplicates_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts3c25bdc42d93).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestDuplicates > a single file gives no group | passed |
| TestDuplicates > contents differing only by a trailing newline are not identical | passed |
| TestDuplicates > contents differing only in letter case are not identical | passed |
| TestDuplicates > empty input gives no group | passed |
| TestDuplicates > files of the same size with different content are not grouped | passed |
| TestDuplicates > files whose content is unique are not reported | passed |
| TestDuplicates > files with empty content are identical to each other | passed |
| TestDuplicates > identical binary content with NUL and multibyte bytes is grouped byte for byte | passed |
| TestDuplicates > identical content under different file names is grouped | passed |
| TestDuplicates > only the same-content files are grouped when a third file differs in size | passed |
| TestDuplicates > several groups each contain only the files with the same content | passed |
| TestDuplicates > three files with identical content form one group of three | passed |
| TestDuplicates > two files with identical content form one group | passed |
