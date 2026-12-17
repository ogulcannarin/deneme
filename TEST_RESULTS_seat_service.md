# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_seat_service.py`, the acceptance suite the task owner approved before any code was written (ts4cd4458b7e25).
- Run: docker sandbox, `python -m unittest -v test_seat_service.py`.
- Result: 36 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_book_duplicate_person_raises_valueerror | passed |
| test_book_empty_person_raises_valueerror | passed |
| test_book_fills_event_exactly_to_capacity | passed |
| test_book_full_event_raises_valueerror | passed |
| test_book_unknown_event_raises_keyerror | passed |
| test_cancel_frees_a_seat | passed |
| test_cancel_unknown_event_raises_keyerror | passed |
| test_cancel_unregistered_person_raises_valueerror | passed |
| test_create_event_accepts_capacity_one | passed |
| test_create_event_rejects_blank_name | passed |
| test_create_event_rejects_capacity_below_one | passed |
| test_create_event_returns_ids_in_sequence | passed |
| test_delete_booking_returns_200_with_remaining | passed |
| test_delete_booking_unknown_event_returns_404 | passed |
| test_delete_booking_unregistered_returns_409 | passed |
| test_error_bodies_have_error_key | passed |
| test_failed_book_leaves_record_unchanged | passed |
| test_failed_cancel_leaves_record_unchanged | passed |
| test_failed_create_does_not_consume_id | passed |
| test_get_event_returns_info | passed |
| test_get_unknown_event_returns_404 | passed |
| test_handle_uses_given_service | passed |
| test_info_lists_attendees_in_registration_order | passed |
| test_info_returns_name_capacity_remaining_attendees | passed |
| test_info_unknown_event_raises_keyerror | passed |
| test_non_numeric_id_returns_404 | passed |
| test_post_bookings_duplicate_returns_409 | passed |
| test_post_bookings_empty_person_returns_409 | passed |
| test_post_bookings_full_event_returns_409 | passed |
| test_post_bookings_missing_person_returns_409 | passed |
| test_post_bookings_returns_201_with_remaining | passed |
| test_post_bookings_unknown_event_returns_404 | passed |
| test_post_bookings_unknown_event_without_person_returns_404 | passed |
| test_post_events_invalid_data_returns_400 | passed |
| test_post_events_returns_201_with_id | passed |
| test_unknown_route_returns_404 | passed |

Run them locally from this folder: `python -m unittest -v test_seat_service.py`.
