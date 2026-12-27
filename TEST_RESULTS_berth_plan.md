# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_berth_plan.py`, the acceptance suite the task owner approved before any code was written (ts6a1d57fbdcb6).
- Run: docker sandbox, `python -m unittest -v test_berth_plan.py`.
- Result: 43 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_assign_returns_entry_fields | passed |
| test_berth_small_positive_values_accepted | passed |
| test_berth_zero_capacity_rejected | passed |
| test_berth_zero_depth_rejected | passed |
| test_berth_zero_length_rejected | passed |
| test_cargo_above_capacity_is_unplaced | passed |
| test_cargo_exactly_capacity_accepted | passed |
| test_depth_equal_to_berth_accepted | passed |
| test_early_arrival_keeps_planned_berth_start | passed |
| test_early_arrival_updates_entry_arrival | passed |
| test_early_arrival_waiting_fee | passed |
| test_failed_update_leaves_entry_unchanged | passed |
| test_fee_negative_rejected | passed |
| test_fee_zero_accepted | passed |
| test_late_arrival_pays_nothing | passed |
| test_late_arrival_updates_entry | passed |
| test_late_update_into_full_period_raises | passed |
| test_late_update_to_period_with_room_accepted | passed |
| test_length_equal_to_berth_accepted | passed |
| test_no_berth_deep_enough_is_unplaced | passed |
| test_no_berth_long_enough_is_unplaced | passed |
| test_on_arrival_berth_pays_nothing | passed |
| test_own_cargo_not_counted_twice | passed |
| test_period_is_one_hour_from_floor_of_start | passed |
| test_same_rate_for_every_ship | passed |
| test_second_ship_moved_to_other_berth | passed |
| test_shared_capacity_exact_total_accepted | passed |
| test_shared_capacity_refuses_second_ship | passed |
| test_ship_negative_cargo_rejected | passed |
| test_ship_negative_depth_rejected | passed |
| test_ship_negative_length_rejected | passed |
| test_ship_placed_at_berth_long_enough | passed |
| test_ship_placed_at_deep_enough_berth | passed |
| test_ship_zero_cargo_accepted | passed |
| test_unplaced_entry_is_marked | passed |
| test_unplaced_ship_does_not_stop_others | passed |
| test_unplaced_ship_waiting_fee_is_zero | passed |
| test_update_frees_old_period_capacity | passed |
| test_update_to_same_time_keeps_start | passed |
| test_update_unknown_ship_raises_keyerror | passed |
| test_updated_ship_still_on_fitting_berth | passed |
| test_waiting_fee_multiplies_rate | passed |
| test_waiting_fee_unknown_ship_raises_keyerror | passed |

Run them locally from this folder: `python -m unittest -v test_berth_plan.py`.
