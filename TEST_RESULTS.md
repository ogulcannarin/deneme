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

- Tests: `test_sales_report.py`, the acceptance suite the task owner approved before any code was written (ts2214e4085489).
- Run: docker sandbox, `python -m unittest -v test_sales_report.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_csv_export_header_only_when_no_regions | passed |
| test_csv_export_region_table | passed |
| test_csv_export_two_decimals | passed |
| test_errors_hold_row_number_and_reason | passed |
| test_fewer_than_three_products | passed |
| test_header_only_gives_empty_report | passed |
| test_invalid_date_rows_reported | passed |
| test_missing_field_rows_reported | passed |
| test_month_totals | passed |
| test_negative_rows_reported | passed |
| test_non_numeric_rows_reported | passed |
| test_region_totals | passed |
| test_round_half_up_after_summing | passed |
| test_top_three_products_by_total | passed |
| test_top_ties_alphabetical | passed |
| test_zero_values_are_valid | passed |

Run them locally from this folder: `python -m unittest -v test_sales_report.py`.
