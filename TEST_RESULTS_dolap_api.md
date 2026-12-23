# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_dolap_api.py`, the acceptance suite the task owner approved before any code was written (ts1d9a7f9b82cf).
- Run: docker sandbox, `python -m unittest -v test_dolap_api.py`.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_already_picked_up_409 | passed |
| test_code_six_digits | passed |
| test_create_app_fresh_each_call | passed |
| test_create_app_returns_fastapi | passed |
| test_create_locker_201 | passed |
| test_create_locker_invalid_size_422 | passed |
| test_date_before_drop_off_422 | passed |
| test_date_query_required | passed |
| test_day_comes_from_request | passed |
| test_days_from_drop_off | passed |
| test_error_order | passed |
| test_failed_pickup_changes_nothing | passed |
| test_fee_table | passed |
| test_get_lockers_id_order | passed |
| test_get_lockers_shows_parcel_id | passed |
| test_locker_ids_increase | passed |
| test_missing_parcel_404 | passed |
| test_missing_parcel_before_other_checks | passed |
| test_module_app_is_fastapi | passed |
| test_no_free_locker_409 | passed |
| test_overdue_invalid_date_422 | passed |
| test_overdue_item_fields | passed |
| test_overdue_sort | passed |
| test_overdue_threshold | passed |
| test_parcel_created_201 | passed |
| test_parcel_invalid_date_422 | passed |
| test_parcel_invalid_size_422 | passed |
| test_parcel_missing_field_422 | passed |
| test_parcel_wrong_type_422 | passed |
| test_pickup_200_empties_locker | passed |
| test_pickup_invalid_date_422 | passed |
| test_pickup_missing_field_422 | passed |
| test_recipient_length_bounds | passed |
| test_rejected_post_uses_no_id | passed |
| test_size_fit_rule | passed |
| test_smallest_fitting_locker | passed |
| test_wrong_code_403 | passed |

Run them locally from this folder: `python -m unittest -v test_dolap_api.py`.
