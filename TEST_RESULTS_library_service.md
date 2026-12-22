# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_library_api.py`, the acceptance suite the task owner approved before any code was written (ts59de531d3b9f).
- Run: docker sandbox, `python -m unittest -v test_library_api.py`.
- Result: 54 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_book_stores_fields_and_available_equals_copies | passed |
| test_blank_member_name_rejected | passed |
| test_book_crud_over_http | passed |
| test_borrow_without_free_copy_conflicts_and_changes_nothing | passed |
| test_data_survives_restart | passed |
| test_delete_book_with_active_loan_conflicts | passed |
| test_fine_per_day_argument_is_used | passed |
| test_invalid_book_body_gives_422 | passed |
| test_invalid_book_fields_raise_value_error | passed |
| test_late_return_charges_default_fine_per_day | passed |
| test_loan_conflicts_over_http | passed |
| test_loan_due_date_is_14_days_after_loan | passed |
| test_loan_flow_over_http | passed |
| test_loan_history_per_book_and_member | passed |
| test_member_cannot_hold_fourth_loan | passed |
| test_member_limit_over_http | passed |
| test_on_time_return_has_zero_fine | passed |
| test_overdue_loan_due_on_as_of_not_included | passed |
| test_overdue_loans_lists_active_loans_past_due | passed |
| test_overdue_loans_rejects_non_date | passed |
| test_overdue_loans_sorted_by_due_then_id | passed |
| test_overdue_report_changes_nothing | passed |
| test_overdue_report_days_and_fine | passed |
| test_overdue_report_items_shape_and_order | passed |
| test_overdue_report_missing_or_invalid_as_of_422 | passed |
| test_overdue_report_on_due_date_is_empty | passed |
| test_popular_books_counts_all_loans_including_returned | passed |
| test_popular_books_default_limit_is_5 | passed |
| test_popular_books_invalid_limit_value_error | passed |
| test_popular_books_omits_unloaned_books | passed |
| test_popular_books_route_default_limit_is_5 | passed |
| test_popular_books_route_item_shape | passed |
| test_popular_books_route_limit_below_one_422 | passed |
| test_popular_books_route_limit_one_accepted | passed |
| test_popular_books_route_non_number_422 | passed |
| test_popular_books_sorted_and_limited | passed |
| test_renew_adds_period_to_old_due_date | passed |
| test_renew_after_due_date_conflicts | passed |
| test_renew_before_loan_date_value_error | passed |
| test_renew_many_times_each_adds_period | passed |
| test_renew_on_due_date_allowed | passed |
| test_renew_persists_due_date | passed |
| test_renew_returned_loan_conflicts | passed |
| test_renew_route_error_statuses | passed |
| test_renew_route_returns_updated_loan | passed |
| test_renew_unknown_loan_key_error | passed |
| test_returning_inactive_loan_conflicts | passed |
| test_search_matches_title_or_author_casefold | passed |
| test_swagger_and_openapi_available | passed |
| test_unknown_ids_give_404 | passed |
| test_unknown_ids_raise_key_error | passed |
| test_update_book_replaces_fields | passed |
| test_update_copies_below_loaned_conflicts | passed |
| test_zero_copies_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_library_api.py`.
