# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_oda_api.py`, the acceptance suite the task owner approved before any code was written (ts1da6db5826f0).
- Run: docker sandbox, `python -m unittest -v test_oda_api.py`.
- Result: 54 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_attendees_equal_capacity_accepted | passed |
| test_attendees_zero_or_negative_422 | passed |
| test_back_to_back_allowed | passed |
| test_blank_name_rejected | passed |
| test_booking_201_body | passed |
| test_booking_ending_at_midnight_excluded | passed |
| test_booking_from_previous_day_spanning_included | passed |
| test_booking_ids_global_sequence | passed |
| test_booking_starting_at_midnight_next_day_excluded | passed |
| test_bookings_only_of_that_room | passed |
| test_bookings_room_not_found_404 | passed |
| test_bookings_sorted_by_start | passed |
| test_capacity_checked_before_conflict | passed |
| test_capacity_lower_bound | passed |
| test_capacity_upper_bound | passed |
| test_capacity_wrong_type_or_missing_rejected | passed |
| test_containing_or_overlapping_conflict_409 | passed |
| test_create_app_returns_fastapi | passed |
| test_create_room_201_body | passed |
| test_date_filter_only_that_day | passed |
| test_date_with_no_bookings_empty | passed |
| test_delete_204_no_body | passed |
| test_delete_missing_booking_404 | passed |
| test_deleted_booking_not_listed | passed |
| test_duplicate_name_409 | passed |
| test_duplicate_name_case_insensitive_and_trimmed | passed |
| test_each_app_starts_empty_and_separate | passed |
| test_end_before_start_422 | passed |
| test_end_before_start_checked_before_capacity | passed |
| test_end_equal_start_422 | passed |
| test_invalid_calendar_time_422 | passed |
| test_invalid_date_422 | passed |
| test_invalid_time_format_422 | passed |
| test_min_capacity_above_all_returns_empty | passed |
| test_min_capacity_includes_equal_and_above | passed |
| test_min_capacity_non_integer_422 | passed |
| test_min_capacity_zero_or_negative_returns_all | passed |
| test_missing_field_422 | passed |
| test_module_app_is_empty_fastapi | passed |
| test_name_is_trimmed_in_response_and_storage | passed |
| test_name_length_counted_after_trim | passed |
| test_name_missing_or_wrong_type_rejected | passed |
| test_name_of_50_chars_accepted | passed |
| test_name_of_51_chars_rejected | passed |
| test_nonexistent_room_invalid_body_422 | passed |
| test_rejected_booking_does_not_consume_id | passed |
| test_rejected_room_does_not_consume_id | passed |
| test_room_ids_start_at_one_and_increase | passed |
| test_room_not_found_404 | passed |
| test_room_too_small_409 | passed |
| test_same_time_other_room_allowed | passed |
| test_sorted_by_capacity_then_id | passed |
| test_time_conflict_409 | passed |
| test_title_blank_422 | passed |

Run them locally from this folder: `python -m unittest -v test_oda_api.py`.
