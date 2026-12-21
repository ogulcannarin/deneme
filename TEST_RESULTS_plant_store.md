# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_plant_store.py`, the acceptance suite the task owner approved before any code was written (ts0b6c938acab7).
- Run: docker sandbox, `python -m unittest -v test_plant_store.py`.
- Result: 20 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python plant_tracker.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_plant_rejects_empty_name | passed |
| test_add_plant_starts_never_watered | passed |
| test_due_boundary_at_interval_days | passed |
| test_due_includes_never_watered | passed |
| test_due_sorted_and_excludes_recent | passed |
| test_duplicate_name_is_rejected | passed |
| test_interval_one_due_after_one_day | passed |
| test_interval_one_is_accepted | passed |
| test_interval_zero_is_rejected | passed |
| test_last_watered_unknown_plant_raises_keyerror | passed |
| test_program_add_then_due_shows_plant | passed |
| test_program_ends_at_end_of_input | passed |
| test_program_invalid_days_does_not_stop | passed |
| test_program_records_kept_between_runs | passed |
| test_program_unknown_plant_does_not_stop | passed |
| test_program_watered_plant_not_due | passed |
| test_records_kept_between_tracker_instances | passed |
| test_water_records_time | passed |
| test_water_replaces_previous_time | passed |
| test_water_unknown_plant_raises_keyerror | passed |

Run them locally from this folder: `python -m unittest -v test_plant_store.py`.
