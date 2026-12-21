# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_plant_watering_store.py`, the acceptance suite the task owner approved before any code was written (ts0b0563b47635).
- Run: docker sandbox, `python -m unittest -v test_plant_watering_store.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python plant_watering_program.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_add_plant_accepts_one_day_interval | passed |
| test_add_plant_has_no_watering_yet | passed |
| test_add_plant_rejects_negative_interval | passed |
| test_add_plant_rejects_zero_interval | passed |
| test_due_lists_in_addition_order | passed |
| test_due_on_exact_boundary_day | passed |
| test_due_uses_each_plant_own_interval | passed |
| test_last_watered_unknown_plant_raises_keyerror | passed |
| test_multi_word_name_library | passed |
| test_never_watered_plant_is_due | passed |
| test_program_add_two_and_list_shows_both | passed |
| test_program_data_kept_after_restart | passed |
| test_program_due_boundary | passed |
| test_program_due_shows_due_and_hides_others | passed |
| test_program_invalid_date_exit_2 | passed |
| test_program_multi_word_name | passed |
| test_program_never_watered_due | passed |
| test_program_water_then_list_shows_date | passed |
| test_program_zero_interval_exit_2 | passed |
| test_water_replaces_previous_date | passed |
| test_water_sets_last_watering_date | passed |
| test_water_unknown_plant_raises_keyerror | passed |

Run them locally from this folder: `python -m unittest -v test_plant_watering_store.py`.
