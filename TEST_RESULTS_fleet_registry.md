# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fleet.py`, the acceptance suite the task owner approved before any code was written (tsa89c116f3c97).
- Run: docker sandbox, `python -m unittest -v test_fleet.py`.
- Result: 49 passed, 0 failed.
- Reviewer verdict: changes_requested (OPEN OBJECTION: it was not resolved; the task owner decided to deliver).
  - `fleet_registry.py` line 534: The request says every existing behaviour must stay the same, but the rewrite changed what `compare` raises for a non-integer id. The approved product raised `ValueError('vehicle ids must be integers')`; this version raises `LookupError`. It also no longer accepts other sequences such as `range`, wh Case: svc.compare([1, 'x']) with vehicle 1 existing: before ValueError, now LookupError (the API returns 404 instead of 422).
  - `fleet_registry.py` line 511: The rewrite moved the vehicle lookup ahead of the `current_year` check. An unknown id combined with an invalid `current_year` now raises `LookupError`, where the approved product raised `ValueError`. Existing behaviour is supposed to be unchanged. Case: svc.estimate_value(999, current_year=1000): before ValueError, now LookupError.

| Test | Result |
|---|---|
| test_boundary_values_accepted_and_just_outside_rejected | passed |
| test_brand_summary_count_average_and_lowest | passed |
| test_brand_summary_empty_and_deleted_excluded | passed |
| test_brand_summary_orders_by_count_then_brand | passed |
| test_brand_summary_uses_current_price | passed |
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
| test_price_drops_compares_with_first_recorded_price | passed |
| test_price_drops_excludes_rises_and_unchanged | passed |
| test_price_drops_fields_and_drop_amount | passed |
| test_price_drops_hides_deleted_vehicles | passed |
| test_price_drops_invalid_min_percent_value_error | passed |
| test_price_drops_limits_1_and_100_accepted | passed |
| test_price_drops_orders_by_drop_then_id | passed |
| test_price_drops_threshold_inclusive | passed |
| test_price_filter_combines_with_other_filters | passed |
| test_price_filter_hides_deleted_vehicles | passed |
| test_price_history_kept_after_delete | passed |
| test_price_history_records_creation_and_price_changes | passed |
| test_price_range_inclusive_both_ends | passed |
| test_rest_brand_summary_list_and_rounding | passed |
| test_rest_crud_end_to_end | passed |
| test_rest_data_persists_across_apps_on_same_file | passed |
| test_rest_docs_and_openapi_available | passed |
| test_rest_invalid_input_gives_422 | passed |
| test_rest_price_drops_default_param_and_422 | passed |
| test_rest_valuation_endpoint_returns_non_negative_value | passed |
| test_update_partial_keeps_other_fields | passed |
| test_zero_bound_accepted_negative_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_fleet.py`.
