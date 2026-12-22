# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `size_text_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (tsf3d81fbb9500).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestHumanSize > 1023 bytes is the largest size shown in bytes as 1023 B | passed |
| TestHumanSize > 1024 TB is shown in TB as 1024,0 TB because no larger unit exists | passed |
| TestHumanSize > 1024 bytes is shown as 1,0 KB | passed |
| TestHumanSize > 1048575 bytes rounds to 1024,0 KB and keeps the KB unit chosen from the exact value | passed |
| TestHumanSize > 1048576 bytes is shown as 1,0 MB | passed |
| TestHumanSize > 1073741823 bytes rounds to 1024,0 MB and keeps the MB unit chosen from the exact value | passed |
| TestHumanSize > 1073741824 bytes is shown as 1,0 GB | passed |
| TestHumanSize > 1075 bytes is rounded down to the nearest tenth as 1,0 KB | passed |
| TestHumanSize > 1099511627776 bytes is shown as 1,0 TB | passed |
| TestHumanSize > 1100 bytes is rounded to the nearest tenth as 1,1 KB not truncated | passed |
| TestHumanSize > 1536 bytes is shown as 1,5 KB | passed |
| TestHumanSize > 1649267441664 bytes is shown as 1,5 TB | passed |
| TestHumanSize > HumanSize(512) returns "512 B": a size below 1024 bytes is the integer followed by a space and "B" | passed |
| TestHumanSize > one byte is shown as 1 B | passed |
| TestHumanSize > the largest int64 size is shown in TB as 8388608,0 TB | passed |
| TestHumanSize > zero bytes is shown as 0 B | passed |
