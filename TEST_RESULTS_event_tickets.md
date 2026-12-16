# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_event_tickets.py`, the acceptance suite the task owner approved before any code was written (ts249793b6786b).
- Run: docker sandbox, `python -m unittest -v test_event_tickets.py`.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_attendees_registration_order | passed |
| test_book_empty_person_rejected | passed |
| test_book_fills_exactly_capacity | passed |
| test_book_full_event_rejected | passed |
| test_book_unknown_event_key_error | passed |
| test_book_whitespace_person_rejected | passed |
| test_cancel_frees_a_place | passed |
| test_cancel_not_booked_rejected | passed |
| test_cancel_unknown_event_key_error | passed |
| test_capacity_one_accepted | passed |
| test_capacity_zero_rejected | passed |
| test_delete_booking_200 | passed |
| test_delete_not_booked_409 | passed |
| test_delete_unknown_event_404 | passed |
| test_duplicate_booking_rejected | passed |
| test_empty_name_rejected | passed |
| test_error_bodies_have_error_key | passed |
| test_events_are_independent | passed |
| test_failed_book_full_leaves_records | passed |
| test_failed_cancel_leaves_records | passed |
| test_failed_create_does_not_consume_id | passed |
| test_failed_duplicate_leaves_records | passed |
| test_first_id_is_one | passed |
| test_get_event_200 | passed |
| test_get_unknown_event_404 | passed |
| test_handle_keeps_no_state | passed |
| test_handle_uses_given_service | passed |
| test_ids_count_up_in_creation_order | passed |
| test_info_fields | passed |
| test_info_unknown_event_key_error | passed |
| test_name_stored_as_given | passed |
| test_negative_capacity_rejected | passed |
| test_new_event_info_empty | passed |
| test_non_numeric_id_get_404 | passed |
| test_non_numeric_id_post_booking_404 | passed |
| test_person_match_case_sensitive | passed |
| test_post_booking_201 | passed |
| test_post_booking_duplicate_409 | passed |
| test_post_booking_empty_person_409 | passed |
| test_post_booking_full_409 | passed |
| test_post_booking_missing_person_409 | passed |
| test_post_booking_unknown_event_404 | passed |
| test_post_booking_unknown_event_empty_person_404 | passed |
| test_post_booking_unknown_event_missing_person_404 | passed |
| test_post_events_capacity_zero_400 | passed |
| test_post_events_creates | passed |
| test_post_events_empty_name_400 | passed |
| test_post_events_missing_capacity_400 | passed |
| test_post_events_missing_name_400 | passed |
| test_post_events_no_body_400 | passed |
| test_post_events_second_id | passed |
| test_post_events_whitespace_name_400 | passed |
| test_unknown_method_404 | passed |
| test_unknown_path_404 | passed |
| test_whitespace_name_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_event_tickets.py`.
