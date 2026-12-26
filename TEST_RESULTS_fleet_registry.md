# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fleet.py`, the acceptance suite the task owner approved before any code was written (ts421ce542a88d).
- Run: docker sandbox, `python -m unittest -v test_fleet.py`.
- Result: 61 passed, 0 failed.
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
| test_invalid_price_bound_raises_value_error | passed |
| test_invalid_sort_raises_value_error | passed |
| test_invalid_update_raises_and_keeps_stored_values | passed |
| test_list_filters_and_pagination | passed |
| test_min_greater_than_max_raises_value_error | passed |
| test_missing_vehicle_raises_lookup_error | passed |
| test_no_sort_keeps_id_order | passed |
| test_older_and_higher_mileage_vehicles_estimate_lower | passed |
| test_one_sided_price_bound | passed |
| test_pagination_applies_after_price_filter | passed |
| test_price_bounds_accept_decimal_int_and_numeric_text | passed |
| test_price_bounds_default_to_not_given | passed |
| test_price_filter_combines_with_other_filters | passed |
| test_price_filter_hides_deleted_vehicles | passed |
| test_price_history_kept_after_delete | passed |
| test_price_history_records_creation_and_price_changes | passed |
| test_price_range_inclusive_both_ends | passed |
| test_price_sorted_as_number | passed |
| test_rest_crud_end_to_end | passed |
| test_rest_data_persists_across_apps_on_same_file | passed |
| test_rest_docs_and_openapi_available | passed |
| test_rest_invalid_input_gives_422 | passed |
| test_rest_invalid_sort_gives_422 | passed |
| test_rest_restore_missing_or_active_gives_404 | passed |
| test_rest_restore_returns_200_with_vehicle | passed |
| test_rest_sort_parameter | passed |
| test_rest_summary_empty_average_is_null | passed |
| test_rest_summary_excludes_deleted | passed |
| test_rest_summary_returns_200_with_json_object | passed |
| test_rest_summary_route_not_captured_by_vehicle_id | passed |
| test_rest_valuation_endpoint_returns_non_negative_value | passed |
| test_restore_keeps_price_history | passed |
| test_restore_makes_vehicle_visible_again | passed |
| test_restore_missing_or_active_raises_lookup_error | passed |
| test_restore_returns_same_shape_as_get | passed |
| test_sort_applied_after_filter_before_paging | passed |
| test_sort_ascending_by_each_field | passed |
| test_sort_descending_with_minus_prefix | passed |
| test_sort_ties_keep_smaller_id_first | passed |
| test_summary_all_deleted_is_empty_and_restore_counts_again | passed |
| test_summary_brand_is_case_sensitive | passed |
| test_summary_count_matches_list_and_brand_counts_add_up | passed |
| test_summary_counts_brands_and_exact_average | passed |
| test_summary_empty_inventory | passed |
| test_summary_excludes_soft_deleted | passed |
| test_summary_multiple_vehicles_same_brand | passed |
| test_update_partial_keeps_other_fields | passed |
| test_zero_bound_accepted_negative_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_fleet.py`.
