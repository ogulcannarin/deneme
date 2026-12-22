# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fuel_log.py`, the acceptance suite the task owner approved before any code was written (tsbf2da6f057ba).
- Run: docker sandbox, `python -m unittest -v test_fuel_log.py`.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python fuel_tracker.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_refuel_is_listed_in_entry_order | passed |
| test_average_changes_after_new_refuel | passed |
| test_average_excludes_first_refuel_litres | passed |
| test_average_none_with_no_refuels | passed |
| test_average_none_with_one_refuel | passed |
| test_average_same_after_restart | passed |
| test_average_two_refuels_is_a_value | passed |
| test_average_uses_first_to_last_distance | passed |
| test_program_add_confirms_and_shows_average | passed |
| test_program_keeps_refuels_across_starts | passed |
| test_program_one_refuel_asks_for_two | passed |
| test_program_two_refuels_show_average | passed |
| test_refuel_keeps_three_values | passed |
| test_refuels_empty_when_nothing_added | passed |
| test_refuels_survive_new_instance_on_same_file | passed |

Run them locally from this folder: `python -m unittest -v test_fuel_log.py`.
