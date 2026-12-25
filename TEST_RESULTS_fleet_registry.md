# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fleet.py`, the acceptance suite the task owner approved before any code was written (tsc539a60aac05).
- Run: docker sandbox, `python -m unittest -v test_fleet.py`.
- Result: 53 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_boundary_values_accepted_and_just_outside_rejected | passed |
| test_brand_summary_average_rounds_half_up | passed |
| test_brand_summary_brand_names_compared_exactly | passed |
| test_brand_summary_empty_without_active_vehicles | passed |
| test_brand_summary_excludes_deleted_vehicles | passed |
| test_brand_summary_keys_count_and_prices | passed |
| test_brand_summary_orders_by_count_then_brand | passed |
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
| test_invalid_price_bound_raises_value_error | passed |
| test_invalid_update_raises_and_keeps_stored_values | passed |
| test_list_filters_and_pagination | passed |
| test_min_greater_than_max_raises_value_error | passed |
| test_missing_vehicle_raises_lookup_error | passed |
| test_older_and_higher_mileage_vehicles_estimate_lower | passed |
| test_one_sided_price_bound | passed |
| test_pagination_applies_after_price_filter | passed |
| test_price_bounds_accept_decimal_int_and_numeric_text | passed |
| test_price_bounds_default_to_not_given | passed |
| test_price_drops_default_min_percent_is_ten | passed |
| test_price_drops_excludes_deleted | passed |
| test_price_drops_first_price_is_first_recorded | passed |
| test_price_drops_keys_types_and_values | passed |
| test_price_drops_min_percent_bounds | passed |
| test_price_drops_order_by_drop_then_id | passed |
| test_price_drops_threshold_inclusive | passed |
| test_price_filter_combines_with_other_filters | passed |
| test_price_filter_hides_deleted_vehicles | passed |
| test_price_history_kept_after_delete | passed |
| test_price_history_records_creation_and_price_changes | passed |
| test_price_range_inclusive_both_ends | passed |
| test_rest_brand_summary_returns_list | passed |
| test_rest_crud_end_to_end | passed |
| test_rest_data_persists_across_apps_on_same_file | passed |
| test_rest_docs_and_openapi_available | passed |
| test_rest_invalid_input_gives_422 | passed |
| test_rest_price_drops_default_and_min_percent | passed |
| test_rest_price_drops_invalid_min_percent_422 | passed |
| test_rest_price_drops_json_numbers | passed |
| test_rest_price_drops_route_keeps_vehicle_route | passed |
| test_rest_valuation_endpoint_returns_non_negative_value | passed |
| test_update_partial_keeps_other_fields | passed |
| test_zero_bound_accepted_negative_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_fleet.py`.
