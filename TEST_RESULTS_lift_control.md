# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_lift_control.py`, the acceptance suite the task owner approved before any code was written (tsd86cb7fd667b).
- Run: docker sandbox, `python -m unittest -v test_lift_control.py`.
- Result: 34 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_call_down_on_bottom_floor_rejected | passed |
| test_call_edge_floors_accepted | passed |
| test_call_invalid_floor_or_direction_rejected | passed |
| test_call_on_current_floor_opens_without_direction | passed |
| test_call_up_on_top_floor_rejected | passed |
| test_default_start_is_floor_zero | passed |
| test_direction_kept_while_requests_remain | passed |
| test_direction_none_after_last_request_deleted | passed |
| test_direction_none_moves_one_floor_toward_request | passed |
| test_direction_none_open_deletes_all_three_requests | passed |
| test_down_call_not_served_going_up | passed |
| test_down_direction_stops_for_down_call | passed |
| test_fewer_than_two_floors_rejected | passed |
| test_moves_down_one_floor_toward_lower_request | passed |
| test_nearest_request_closer_below | passed |
| test_nearest_request_tie_goes_above | passed |
| test_new_lift_starts_at_start_floor_without_direction | passed |
| test_only_own_direction_call_deleted | passed |
| test_pending_does_not_change_state | passed |
| test_pending_sorted_unique_all_request_types | passed |
| test_press_edge_floors_accepted | passed |
| test_press_outside_range_rejected | passed |
| test_repeated_requests_change_nothing | passed |
| test_reversal_moves_in_new_direction | passed |
| test_reversal_opens_for_call_in_new_direction | passed |
| test_run_ends_idle_with_no_pending | passed |
| test_run_opens_at_start_floor | passed |
| test_run_returns_open_floors_in_order | passed |
| test_run_without_requests_returns_empty | passed |
| test_spec_example_returns_5_then_2 | passed |
| test_start_outside_range_rejected | passed |
| test_step_idle_without_requests | passed |
| test_step_open_at_current_floor_without_direction | passed |
| test_stops_for_call_in_own_direction | passed |

Run them locally from this folder: `python -m unittest -v test_lift_control.py`.
