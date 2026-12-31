# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_operating_planner.py`, the acceptance suite the task owner approved before any code was written (ts35c5e4881d6c).
- Run: docker sandbox, `python -m unittest -v test_operating_planner.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_cleaning_gap_in_one_room | passed |
| test_device_count_allows_exact_number_in_use | passed |
| test_emergency_displaces_planned_surgery | passed |
| test_emergency_in_free_slot_keeps_other_surgeries | passed |
| test_overrun_conflict_moves_unstarted_and_keeps_started | passed |
| test_overrun_past_day_end_is_postponed | passed |
| test_overrun_without_conflict_keeps_plan | passed |
| test_planner_constructor_plans_the_day | passed |
| test_postponed_retried_when_overrun_shortened | passed |
| test_room_never_holds_two_surgeries_at_once | passed |
| test_second_emergency_waits_and_is_not_displaced | passed |
| test_single_device_blocks_overlap | passed |
| test_surgeon_is_any_free_string | passed |
| test_surgeon_never_in_two_surgeries_at_once | passed |
| test_surgery_ending_on_day_end_is_placed | passed |
| test_surgery_past_day_end_is_postponed | passed |
| test_zero_cleaning_allows_back_to_back | passed |

Run them locally from this folder: `python -m unittest -v test_operating_planner.py`.
