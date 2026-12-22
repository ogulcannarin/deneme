# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_weight_tracker.py`, the acceptance suite the task owner approved before any code was written (tsc03dfc19d90f).
- Run: docker sandbox, `python -m unittest -v test_weight_tracker.py`.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python bmi_tracker.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_accepts_tiny_positive_weight | passed |
| test_add_rejects_invalid_date | passed |
| test_add_rejects_nonpositive_weight | passed |
| test_add_stores_entry | passed |
| test_bmi_accepts_small_positive_values | passed |
| test_bmi_formula | passed |
| test_bmi_rejects_nonpositive_height | passed |
| test_bmi_rejects_nonpositive_weight | passed |
| test_bmi_uses_latest_entry | passed |
| test_bmi_without_entry_raises | passed |
| test_bmi_without_height_raises | passed |
| test_change_since_start_latest_minus_first | passed |
| test_change_single_entry_zero | passed |
| test_change_without_entries_raises | passed |
| test_entries_persist_across_instances | passed |
| test_entries_sorted_oldest_first | passed |
| test_missing_file_is_empty | passed |
| test_program_continues_after_invalid_input | passed |
| test_program_keeps_weights_after_restart | passed |
| test_program_lists_entries_with_dates | passed |
| test_program_shows_bmi_from_latest_weight | passed |
| test_program_shows_change_in_kg | passed |
| test_set_height_rejects_nonpositive | passed |

Run them locally from this folder: `python -m unittest -v test_weight_tracker.py`.
