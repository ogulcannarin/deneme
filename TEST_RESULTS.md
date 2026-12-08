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

- Tests: `test_clinic_api.py`, the acceptance suite the task owner approved before any code was written (tsc6a312c0cc55).
- Run: docker sandbox, `python -m unittest -v test_clinic_api.py`.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_api_booking_status_codes | passed |
| test_api_free_slots_and_patient_appointments | passed |
| test_api_working_hours_put | passed |
| test_blank_name_rejected | passed |
| test_book_off_grid_rejected | passed |
| test_book_outside_hours_rejected | passed |
| test_book_past_rejected | passed |
| test_cancel_frees_slot_and_keeps_row | passed |
| test_data_survives_restart | passed |
| test_doctor_overlap_rejected | passed |
| test_double_cancel_and_unknown_id | passed |
| test_free_slots_follow_interval_start_grid | passed |
| test_invalid_intervals_rejected | passed |
| test_list_and_view_doctor | passed |
| test_list_and_view_patient | passed |
| test_openapi_and_swagger_served | passed |
| test_patient_appointments_split_past_upcoming | passed |
| test_patient_overlap_rejected | passed |
| test_register_returns_id_and_name | passed |
| test_several_intervals_free_slots | passed |
| test_unknown_doctor_hours_key_error | passed |
| test_weekday_out_of_range | passed |
| test_working_hours_replace | passed |

Run them locally from this folder: `python -m unittest -v test_clinic_api.py`.
