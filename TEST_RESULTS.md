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

- Tests: `test_order_machine.py`, the acceptance suite the task owner approved before any code was written (ts4cee6b0a9ca8).
- Run: docker sandbox, `python -m unittest -v test_order_machine.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_allowed_transitions_change_state | passed |
| test_default_clock_records_datetime_timestamp | passed |
| test_disallowed_transition_error_names_both_states_and_keeps_state | passed |
| test_disallowed_transitions_raise_value_error | passed |
| test_history_entry_has_from_to_timestamp_and_note | passed |
| test_history_holds_only_successful_transitions | passed |
| test_history_keeps_transition_order | passed |
| test_history_note_is_none_when_not_given | passed |
| test_history_records_previous_new_state_and_note | passed |
| test_history_timestamps_come_from_clock | passed |
| test_new_order_starts_in_created_with_empty_history | passed |
| test_repository_lists_orders_in_given_state_in_insertion_order | passed |
| test_repository_reflects_orders_current_state | passed |
| test_terminal_states_reject_every_transition | passed |

Run them locally from this folder: `python -m unittest -v test_order_machine.py`.
