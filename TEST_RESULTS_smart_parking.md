# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_smart_parking.py`, the acceptance suite the task owner approved before any code was written (ts74bb216d0080).
- Run: docker sandbox, `python -m unittest -v test_smart_parking.py`.
- Result: 37 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_constructor_rejects_duplicates | passed |
| test_constructor_rejects_empty_list | passed |
| test_fee_exact_hours | passed |
| test_fee_hour_boundaries | passed |
| test_fee_negative_minutes_refused | passed |
| test_fee_negative_rate_refused | passed |
| test_fee_returns_float | passed |
| test_fee_rounds_partial_hour_up | passed |
| test_fee_zero_minutes_is_zero | passed |
| test_fee_zero_rate_is_zero | passed |
| test_free_spaces_empty_when_all_taken | passed |
| test_free_spaces_in_lot_order | passed |
| test_module_docstring_title | passed |
| test_occupy_occupied_space_refused | passed |
| test_occupy_removes_space_from_free_list | passed |
| test_occupy_unknown_space_key_error | passed |
| test_recommend_first_free_in_lot_order | passed |
| test_recommend_no_free_space_raises_value_error | passed |
| test_recommend_skips_occupied_space | passed |
| test_recommend_skips_reserved_space | passed |
| test_release_free_space_refused | passed |
| test_release_negative_minutes_refused | passed |
| test_release_reserved_but_not_occupied_refused | passed |
| test_release_returns_space_to_free_list | passed |
| test_release_unknown_space_key_error | passed |
| test_release_zero_minutes_accepted | passed |
| test_reserve_free_space_then_not_recommended | passed |
| test_reserve_occupied_space_refused | passed |
| test_reserve_removes_space_from_free_list | passed |
| test_reserve_reserved_space_refused | passed |
| test_reserve_unknown_space_key_error | passed |
| test_reserved_for_same_plate_can_occupy | passed |
| test_reserved_owner_not_reported | passed |
| test_unreserved_space_not_reported | passed |
| test_wrong_parking_unknown_space_key_error | passed |
| test_wrong_vehicle_in_reserved_space_is_reported | passed |
| test_wrong_vehicle_occupied_space_not_free | passed |

Run them locally from this folder: `python -m unittest -v test_smart_parking.py`.
