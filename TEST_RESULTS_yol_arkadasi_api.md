# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_yol_arkadasi_api.py`, the acceptance suite the task owner approved before any code was written (ts3c64b7a8a931).
- Run: docker sandbox, `python -m unittest -v test_yol_arkadasi_api.py`.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_arrival_search_matches_part_of_place_name | passed |
| test_cancel_by_maker_returns_cancelled_true | passed |
| test_cancel_by_other_passenger_is_refused_with_403 | passed |
| test_cancel_releases_seat | passed |
| test_create_trip_returns_201_with_free_seats_equal_to_seats | passed |
| test_create_trip_returns_given_fields | passed |
| test_departure_search_ignores_letter_case | passed |
| test_departure_search_matches_part_of_place_name | passed |
| test_driver_cannot_reserve_own_trip | passed |
| test_each_passenger_reservation_lowers_free_seats | passed |
| test_last_free_seat_can_be_reserved | passed |
| test_released_seat_can_be_taken_again | passed |
| test_repeat_reservation_returns_existing_reservation | passed |
| test_reserve_decreases_free_seats_by_one | passed |
| test_reserve_is_refused_with_409_when_no_free_seat | passed |
| test_reserve_returns_201_with_trip_id_and_passenger | passed |
| test_search_excludes_trip_whose_place_does_not_match | passed |
| test_search_result_contains_seats_and_free_seats | passed |
| test_search_with_both_texts_needs_both_to_match | passed |

Run them locally from this folder: `python -m unittest -v test_yol_arkadasi_api.py`.
