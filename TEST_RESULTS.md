# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.py`, the acceptance suite the task owner approved before any code was written (ts1f360d293c07).
- Run: docker sandbox, `python -m unittest -v test_feature.py`.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_boundary_values_accepted_and_just_outside_rejected | passed |
| test_compare_rejects_bad_counts_duplicates_and_unknown_ids | passed |
| test_compare_returns_vehicles_in_input_order | passed |
| test_constructor_rejects_empty_or_non_str_path | passed |
| test_create_returns_id_and_eight_keys | passed |
| test_data_survives_new_service_on_same_file | passed |
| test_delete_is_soft_and_hides_vehicle | passed |
| test_enum_values_accepted_others_rejected | passed |
| test_estimate_is_non_negative_and_repeatable | passed |
| test_find_similar_excludes_source_and_deleted_and_respects_limit | passed |
| test_find_similar_ranks_closest_first | passed |
| test_get_and_list_return_created_vehicles | passed |
| test_invalid_payloads_raise_value_error_and_write_nothing | passed |
| test_invalid_update_raises_and_keeps_stored_values | passed |
| test_list_filters_and_pagination | passed |
| test_missing_vehicle_raises_lookup_error | passed |
| test_older_and_higher_mileage_vehicles_estimate_lower | passed |
| test_price_history_kept_after_delete | passed |
| test_price_history_records_creation_and_price_changes | passed |
| test_rest_crud_end_to_end | passed |
| test_rest_data_persists_across_apps_on_same_file | passed |
| test_rest_docs_and_openapi_available | passed |
| test_rest_invalid_input_gives_422 | passed |
| test_rest_valuation_endpoint_returns_non_negative_value | passed |
| test_update_partial_keeps_other_fields | passed |

Run them locally from this folder: `python -m unittest -v test_feature.py`.

# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_library_api.py`, the acceptance suite the task owner approved before any code was written (tsa75edd728fc2).
- Run: docker sandbox, `python -m unittest -v test_library_api.py`.
- Result: 25 passed, 0 failed.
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
| test_returning_inactive_loan_conflicts | passed |
| test_search_matches_title_or_author_casefold | passed |
| test_swagger_and_openapi_available | passed |
| test_unknown_ids_give_404 | passed |
| test_unknown_ids_raise_key_error | passed |
| test_update_book_replaces_fields | passed |
| test_update_copies_below_loaned_conflicts | passed |
| test_zero_copies_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_library_api.py`.
