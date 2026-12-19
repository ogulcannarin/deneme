# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_garage.py`, the acceptance suite the task owner approved before any code was written (ts615b60e157a9).
- Run: docker sandbox, `python -m unittest -v test_garage.py`.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_car_never_takes_small | passed |
| test_car_takes_large_when_medium_full | passed |
| test_charged_from_16_minutes | passed |
| test_daily_cap_one_day | passed |
| test_day_plus_remainder | passed |
| test_duplicate_plate_raises | passed |
| test_empty_garage_raises_garage_full | passed |
| test_free_counts_per_level_and_size | passed |
| test_garage_full_is_exception_subclass | passed |
| test_hourly_rates_by_kind | passed |
| test_leave_at_entry_minute_allowed | passed |
| test_leave_before_entry_raises_and_keeps_vehicle | passed |
| test_leave_frees_space | passed |
| test_leave_unknown_plate_keyerror | passed |
| test_levels_numbered_from_zero | passed |
| test_lowest_level_first | passed |
| test_lowest_level_wins_over_smaller_size | passed |
| test_motorcycle_sequence_fills_in_order | passed |
| test_motorcycle_takes_smallest_space_first | passed |
| test_motorcycle_uses_medium_and_large_when_small_full | passed |
| test_multi_day | passed |
| test_negative_count_raises | passed |
| test_no_charge_up_to_15_minutes | passed |
| test_no_suitable_space_raises_garage_full | passed |
| test_park_returns_tuple_and_occupies_space | passed |
| test_plate_can_park_again_after_leave | passed |
| test_remainder_capped_at_2000 | passed |
| test_smallest_fitting_size_on_level | passed |
| test_started_hour_counts_fully | passed |
| test_unknown_kind_raises | passed |
| test_unknown_size_in_levels_raises | passed |
| test_van_only_large | passed |
| test_where_returns_location_then_none | passed |
| test_where_unknown_plate_is_none | passed |
| test_worked_example_car_23_hours | passed |
| test_worked_example_car_61_minutes | passed |
| test_worked_example_motorcycle_25_hours | passed |
| test_zero_count_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_garage.py`.
