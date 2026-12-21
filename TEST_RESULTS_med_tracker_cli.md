# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_med_tracker_cli.py`, the acceptance suite the task owner approved before any code was written (ts0923b150a864).
- Run: docker sandbox, `python -m unittest -v test_med_tracker_cli.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python med_tracker_cli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_stores_remaining_count | passed |
| test_dose_on_one_medication_does_not_change_another | passed |
| test_dose_recorded_after_reload_is_saved | passed |
| test_doses_survive_new_instance | passed |
| test_each_dose_reduces_count_by_one | passed |
| test_last_unit_can_be_taken | passed |
| test_medication_and_count_survive_new_instance | passed |
| test_new_medication_has_no_dose_times | passed |
| test_record_dose_appends_times_in_order | passed |
| test_record_dose_reduces_remaining_by_one | passed |
| test_refused_dose_keeps_count_zero_and_times_unchanged | passed |
| test_show_prints_remaining_after_add | passed |
| test_take_then_show_after_restart | passed |
| test_take_with_zero_remaining_exits_with_code_two | passed |
| test_two_doses_are_both_shown | passed |
| test_two_medications_are_kept_separately | passed |
| test_zero_count_is_stored | passed |
| test_zero_remaining_refuses_dose_with_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_med_tracker_cli.py`.
