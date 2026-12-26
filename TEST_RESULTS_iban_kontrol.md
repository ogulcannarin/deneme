# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_iban_kontrol.py`, the acceptance suite the task owner approved before any code was written (ts565a1bfe1448).
- Run: docker sandbox, `python -m unittest -v test_iban_kontrol.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_altered_digit_invalid | passed |
| test_altered_digit_returns_false_not_raise | passed |
| test_empty_invalid | passed |
| test_format_34_groups | passed |
| test_format_empty_raises | passed |
| test_format_gb | passed |
| test_format_invalid_checksum_raises | passed |
| test_format_length_14_raises | passed |
| test_format_lowercase_with_spaces | passed |
| test_format_no_15_last_group_short | passed |
| test_general_rule_any_country_valid | passed |
| test_known_de_valid | passed |
| test_known_fr_27_valid | passed |
| test_known_gb_valid | passed |
| test_known_no_15_valid | passed |
| test_length_14_invalid | passed |
| test_length_15_valid | passed |
| test_length_34_valid | passed |
| test_length_35_invalid | passed |
| test_lowercase_accepted | passed |
| test_spaces_and_lowercase_together | passed |
| test_spaces_ignored | passed |

Run them locally from this folder: `python -m unittest -v test_iban_kontrol.py`.
