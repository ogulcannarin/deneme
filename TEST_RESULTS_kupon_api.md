# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kupon_api.py`, the acceptance suite the task owner approved before any code was written (ts664ebfb8077f).
- Run: docker sandbox, `python -m unittest -v test_kupon_api.py`.
- Result: 42 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_already_used_same_customer_normalized | passed |
| test_blank_customer_422_changes_nothing | passed |
| test_code_length_2_and_21_rejected | passed |
| test_code_length_3_and_20_accepted | passed |
| test_code_non_alnum_rejected | passed |
| test_code_stored_uppercase_and_lookup_ignores_case | passed |
| test_create_app_is_fresh_each_call | passed |
| test_create_echoes_explicit_min_total_and_max_uses | passed |
| test_create_missing_field_rejected_and_nothing_stored | passed |
| test_create_returns_201_with_defaults | passed |
| test_create_wrong_type_rejected | passed |
| test_duplicate_code_409 | passed |
| test_expired_day_after_409 | passed |
| test_expired_last_day_valid | passed |
| test_expiry_uses_body_date_not_clock | passed |
| test_fixed_discount | passed |
| test_fixed_discount_capped_at_total | passed |
| test_fixed_value_bounds | passed |
| test_get_shows_current_uses | passed |
| test_get_unknown_code_404 | passed |
| test_inner_spacing_matters | passed |
| test_invalid_body_422_changes_nothing | passed |
| test_invalid_expires_rejected | passed |
| test_invalid_path_code_422_for_get_quote_redeem | passed |
| test_kind_invalid_rejected | passed |
| test_max_uses_bounds_and_null | passed |
| test_min_total_bounds | passed |
| test_missing_code_404_beats_invalid_body | passed |
| test_module_level_app_is_fastapi | passed |
| test_percent_100_discount_equals_total | passed |
| test_percent_value_bounds | passed |
| test_quote_does_not_change_uses_or_customer_record | passed |
| test_quote_percent_rounds_down | passed |
| test_redeem_returns_same_shape_and_increments_uses | passed |
| test_rule_order_already_used_before_too_low | passed |
| test_rule_order_expired_before_too_low | passed |
| test_rule_order_expired_first | passed |
| test_rule_order_used_up_before_already_used | passed |
| test_total_must_be_at_least_one | passed |
| test_total_too_low_boundary | passed |
| test_unknown_code_404_for_quote_and_redeem | passed |
| test_used_up_at_max_uses | passed |

Run them locally from this folder: `python -m unittest -v test_kupon_api.py`.
