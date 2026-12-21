# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_pill_schedule_store.py`, the acceptance suite the task owner approved before any code was written (ts6f61d102bb71).
- Run: docker sandbox, `python -m unittest -v test_pill_schedule_store.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python pill_schedule_app.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_records_count | passed |
| test_add_shows_all_times | passed |
| test_add_stores_name_with_spaces | passed |
| test_count_does_not_change_by_itself | passed |
| test_program_accepts_multiword_name | passed |
| test_program_ends_at_end_of_input | passed |
| test_program_keeps_counts_after_restart | passed |
| test_program_keeps_medications_after_restart | passed |
| test_program_lists_times_and_counts | passed |
| test_program_requires_data_file_path | passed |
| test_set_count_keeps_other_medications | passed |
| test_set_count_replaces_count | passed |
| test_store_round_trip | passed |
| test_summary_lists_all_medications | passed |

Run them locally from this folder: `python -m unittest -v test_pill_schedule_store.py`.
