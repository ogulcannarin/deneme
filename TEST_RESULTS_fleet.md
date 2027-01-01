# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fleet_2.py`, the acceptance suite the task owner approved before any code was written (tse4fb115c5902).
- Run: docker sandbox, `python -m unittest -v test_fleet_2.py`.
- Result: 31 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_dates_before_booking_are_free | passed |
| test_day_after_end_is_free | passed |
| test_day_before_start_conflict | passed |
| test_deposit_is_fixed_per_class | passed |
| test_deposit_same_for_any_rental_length | passed |
| test_included_km_belongs_to_each_rental | passed |
| test_just_below_limit_no_maintenance | passed |
| test_km_fee_only_beyond_included | passed |
| test_late_and_km_fee_added | passed |
| test_late_fee_per_day | passed |
| test_late_return_flags_next_booking_when_no_vehicle_free | passed |
| test_late_return_moves_next_booking_to_free_vehicle | passed |
| test_maintenance_vehicle_not_rented | passed |
| test_mileage_equal_to_included_is_free | passed |
| test_on_time_return_leaves_next_booking_alone | passed |
| test_overlap_uses_second_vehicle | passed |
| test_overlapping_dates_not_given_same_vehicle | passed |
| test_passing_limit_sends_to_maintenance | passed |
| test_reaching_limit_sends_to_maintenance | passed |
| test_release_makes_vehicle_rentable | passed |
| test_rent_fails_without_free_vehicle_of_class | passed |
| test_rent_gives_vehicle_of_requested_class | passed |
| test_rent_never_gives_higher_class | passed |
| test_rent_returns_distinct_rental_ids | passed |
| test_return_on_end_day_is_not_late | passed |
| test_return_on_start_day_of_next_booking_conflicts | passed |
| test_same_day_handover_is_conflict | passed |
| test_status_available_after_return | passed |
| test_status_rented_after_rent | passed |
| test_total_km_accumulates_over_rentals | passed |
| test_total_resets_after_release | passed |

Run them locally from this folder: `python -m unittest -v test_fleet_2.py`.
