# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_medication_cabinet.py`, the acceptance suite the task owner approved before any code was written (ts93fa19f9d591).
- Run: docker sandbox, `python -m unittest -v test_medication_cabinet.py`.
- Result: 21 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_and_get_returns_same_medication | passed |
| test_add_non_medication_raises_typeerror | passed |
| test_add_stores_under_name | passed |
| test_bad_time_format_rejected | passed |
| test_boundary_times_accepted | passed |
| test_get_unknown_raises_keyerror | passed |
| test_hour_24_rejected | passed |
| test_minute_60_rejected | passed |
| test_names_sorted | passed |
| test_negative_count_rejected | passed |
| test_new_cabinet_is_empty | passed |
| test_remaining_tracked_through_cabinet | passed |
| test_several_medicines_kept_separately | passed |
| test_stores_name_count_and_times | passed |
| test_take_decreases_by_one | passed |
| test_take_down_to_zero | passed |
| test_take_error_is_builtin_value_error | passed |
| test_take_visible_through_cabinet | passed |
| test_take_with_no_pills_raises | passed |
| test_times_returned_sorted | passed |
| test_zero_count_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_medication_cabinet.py`.
