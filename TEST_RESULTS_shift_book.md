# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_shift_book.py`, the acceptance suite the task owner approved before any code was written (tsda447eb57144).
- Run: docker sandbox, `python -m unittest -v test_shift_book.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_api_create_returns_201_with_view | passed |
| test_api_duplicate_signup_is_409 | passed |
| test_api_full_shift_is_409_and_unchanged | passed |
| test_api_get_shows_volunteers | passed |
| test_api_ids_increase | passed |
| test_api_overlap_is_409 | passed |
| test_api_signup_200_lists_volunteer | passed |
| test_api_touching_shifts_allowed | passed |
| test_api_withdraw_frees_place | passed |
| test_api_withdraw_removes_volunteer | passed |
| test_capacity_boundary_exact_accepted_next_refused | passed |
| test_different_volunteers_may_overlap | passed |
| test_full_shift_refuses_sign_up | passed |
| test_open_shift_ids_increase | passed |
| test_overlap_cleared_after_withdraw | passed |
| test_overlapping_shifts_refused | passed |
| test_partly_overlapping_contained_shift_refused | passed |
| test_refused_sign_up_changes_nothing | passed |
| test_same_volunteer_twice_refused | passed |
| test_sign_up_fills_capacity_places | passed |
| test_touching_shifts_do_not_conflict | passed |
| test_withdraw_frees_one_place | passed |

Run them locally from this folder: `python -m unittest -v test_shift_book.py`.
