# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_otopark_api.py`, the acceptance suite the task owner approved before any code was written (ts776534247739).
- Run: docker sandbox, `python -m unittest -v test_otopark_api.py`.
- Result: 46 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_already_inside_checked_before_full | passed |
| test_create_app_new_empty_each_call | passed |
| test_default_capacity_20 | passed |
| test_entry_capacity_boundary | passed |
| test_entry_returns_201_and_fields | passed |
| test_exit_again_404 | passed |
| test_exit_at_entry_time_zero | passed |
| test_exit_before_entry_422_stays_inside | passed |
| test_exit_id_matches_entry | passed |
| test_exit_invalid_body_422 | passed |
| test_exit_not_inside_404 | passed |
| test_exit_plate_normalized | passed |
| test_exit_returns_200_fields | passed |
| test_fee_10_hours_200 | passed |
| test_fee_15_minutes_free | passed |
| test_fee_16_minutes_40 | passed |
| test_fee_24h_200 | passed |
| test_fee_25h_240 | passed |
| test_fee_48h_400 | passed |
| test_fee_60_minutes_40 | passed |
| test_fee_61_minutes_80 | passed |
| test_fee_72h_600 | passed |
| test_fee_block_starts_at_entry | passed |
| test_fee_minutes_field | passed |
| test_full_lot_409 | passed |
| test_full_with_invalid_plate_422 | passed |
| test_ids_start_at_1_and_increase | passed |
| test_invalid_time_422 | passed |
| test_missing_field_422 | passed |
| test_module_app_exists | passed |
| test_plate_invalid_422 | passed |
| test_plate_length_bounds_accepted | passed |
| test_plate_normalized_spaces_and_case | passed |
| test_same_vehicle_other_spacing_already_inside | passed |
| test_status_after_exit | passed |
| test_status_counts_sorted_plates | passed |
| test_status_custom_capacity | passed |
| test_status_empty_default | passed |
| test_turkish_letters_accepted | passed |
| test_visits_closed_fields | passed |
| test_visits_entry_order | passed |
| test_visits_invalid_plate_path_404 | passed |
| test_visits_only_that_vehicle | passed |
| test_visits_open_visit_nulls | passed |
| test_visits_plate_normalized_in_path | passed |
| test_visits_unknown_404 | passed |

Run them locally from this folder: `python -m unittest -v test_otopark_api.py`.
