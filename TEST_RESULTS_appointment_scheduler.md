# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_appointment_scheduler.py`, the acceptance suite the task owner approved before any code was written (ts7d9eb8bc9b37).
- Run: docker sandbox, `python -m unittest -v test_appointment_scheduler.py`.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_availability_end_not_later_than_start_rejected | passed |
| test_book_end_before_start_rejected | passed |
| test_book_end_equal_to_start_rejected | passed |
| test_book_many_end_not_later_rejected | passed |
| test_book_many_naive_datetime_rejected | passed |
| test_booking_before_interval_returns_none | passed |
| test_booking_before_midnight_start_outside_interval | passed |
| test_booking_exactly_equal_to_interval_accepted | passed |
| test_booking_extending_past_interval_end_returns_none | passed |
| test_booking_inside_availability_is_recorded | passed |
| test_cancel_affects_only_named_employee | passed |
| test_cancel_does_not_change_other_bookings | passed |
| test_cancel_frees_span_for_book | passed |
| test_cancel_frees_span_for_book_many | passed |
| test_cancel_identifies_booking_by_utc_instant | passed |
| test_cancel_keeps_availability | passed |
| test_cancel_returns_none | passed |
| test_cancel_then_book_gives_new_customer_record | passed |
| test_cancelled_span_no_longer_blocks_overlap | passed |
| test_conflict_moves_to_other_employee | passed |
| test_different_zone_non_overlapping_accepted | passed |
| test_employees_list_restricts_candidates | passed |
| test_existing_booking_never_removed | passed |
| test_interval_crossing_midnight_booked_inside | passed |
| test_midnight_crossing_booking_conflicts_on_next_day | passed |
| test_naive_datetime_rejected_in_add_availability | passed |
| test_naive_datetime_rejected_in_book | passed |
| test_no_free_employee_returns_none | passed |
| test_omitted_employees_considers_all | passed |
| test_overlapping_booking_same_employee_refused | passed |
| test_priority_and_non_conflicting_both_booked | passed |
| test_priority_served_before_regular_in_same_call | passed |
| test_record_employee_is_single_name | passed |
| test_record_times_are_utc_instants | passed |
| test_results_in_input_order_with_none_for_unfree | passed |
| test_same_instant_in_different_zones_overlaps | passed |
| test_touching_bookings_both_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_appointment_scheduler.py`.
