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

- Tests: `test_bank_ledger.py`, the acceptance suite the task owner approved before any code was written (tsb96ce927d6a7).
- Run: docker sandbox, `python -m unittest -v test_bank_ledger.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_deposit_increases_balance | passed |
| test_excess_withdraw_and_transfer_rejected | passed |
| test_failed_operations_not_recorded | passed |
| test_ledger_assigns_sequence_and_filters_by_account | passed |
| test_ledger_entries_per_account_in_order | passed |
| test_non_positive_amount_rejected | passed |
| test_open_account_starts_at_zero | passed |
| test_statement_rows_balance_after | passed |
| test_tiny_amount_kept_exact | passed |
| test_transfer_moves_amount_keeps_total | passed |
| test_transfer_recorded_once_for_both_accounts | passed |
| test_unknown_account_raises_keyerror | passed |
| test_withdraw_decreases_balance | passed |
| test_withdraw_exact_balance_boundary | passed |

Run them locally from this folder: `python -m unittest -v test_bank_ledger.py`.
