# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `plate_check_acceptance_test.go`, the acceptance suite the task owner approved before any code was written (ts82d634728d0a).
- Run: the pinned Go sandbox image; the result is bound to a signed receipt.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| TestParsePlate > Turkish letters are rejected | passed |
| TestParsePlate > digit group must not start with 0 | passed |
| TestParsePlate > every invalid input gives an error that wraps ErrPlate | passed |
| TestParsePlate > every whitespace character including tab and newline is removed | passed |
| TestParsePlate > examples 34 AB 0123 and 34 QA 123 are rejected with ErrPlate | passed |
| TestParsePlate > four letter group is rejected | passed |
| TestParsePlate > input must be two-digit province, letter group, then digit group | passed |
| TestParsePlate > letters A to Z are accepted except Q W and X | passed |
| TestParsePlate > lower-case letters a-z are converted to upper case | passed |
| TestParsePlate > one letter group requires exactly 4 digits | passed |
| TestParsePlate > other characters after cleaning make the input invalid | passed |
| TestParsePlate > province code from 01 to 81 inclusive is accepted and 00 and 82 rejected | passed |
| TestParsePlate > spaces and hyphens are removed before checking the plate | passed |
| TestParsePlate > three letter group requires 2 or 3 digits | passed |
| TestParsePlate > two letter group requires 3 or 4 digits | passed |
| TestParsePlate > valid input gives Plate with Province Letters and Number | passed |
| TestPlateString > String gives two-digit province, letters and digits separated by single spaces | passed |
| TestPlateString > String of a parsed plate gives the canonical form | passed |
| TestSameVehicle > SameVehicle returns ErrPlate when either string is invalid | passed |
| TestSameVehicle > SameVehicle returns false for different valid plates | passed |
| TestSameVehicle > SameVehicle returns true for the same plate in different spellings | passed |
