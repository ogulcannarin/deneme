# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_tracker.py`, the acceptance suite the task owner approved before any code was written (ts2a4e9b074360).
- Run: docker sandbox, `python -m unittest -v test_tracker.py`.
- Result: 9 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python medicine_tracker.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_multi_word_medicine_shows_times_and_count | passed |
| test_medicines_are_independent | passed |
| test_remaining_is_count_as_added | passed |
| test_remaining_not_changed_by_time_reading | passed |
| test_set_changes_shown_count | passed |
| test_set_remaining_keeps_times | passed |
| test_set_remaining_replaces_count | passed |
| test_times_kept_in_order_added | passed |
| test_two_medicines_both_listed | passed |

Run them locally from this folder: `python -m unittest -v test_tracker.py`.
