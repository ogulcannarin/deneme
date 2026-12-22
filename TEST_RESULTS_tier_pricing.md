# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_tier_pricing.py`, the acceptance suite the task owner approved before any code was written (tsa4561e2a36cf).
- Run: docker sandbox, `python -m unittest -v test_tier_pricing.py`.
- Result: 40 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_line_accepts_negative_base_and_defers_error | passed |
| test_add_line_accepts_zero_qty_and_defers_error | passed |
| test_add_line_returns_none | passed |
| test_base_zero_is_accepted | passed |
| test_different_skus_are_independent | passed |
| test_discount_applies_per_sku_total | passed |
| test_discounted_price_rounds_down_at_10_percent | passed |
| test_discounted_price_rounds_down_at_20_percent | passed |
| test_discounted_price_rounds_down_at_30_percent | passed |
| test_empty_order_total_is_zero | passed |
| test_empty_sku_raises_value_error | passed |
| test_large_order_line_gets_30_percent | passed |
| test_negative_base_raises_value_error | passed |
| test_negative_qty_raises_value_error | passed |
| test_order_total_floors_discounted_unit_price | passed |
| test_order_total_floors_each_sku_separately | passed |
| test_qty_100_gets_30_percent | passed |
| test_qty_10_gets_10_percent | passed |
| test_qty_150_gets_30_percent | passed |
| test_qty_1_has_no_discount | passed |
| test_qty_49_gets_10_percent | passed |
| test_qty_50_gets_20_percent | passed |
| test_qty_99_gets_20_percent | passed |
| test_qty_9_has_no_discount | passed |
| test_qty_zero_raises_value_error | passed |
| test_readd_after_remove_uses_new_price_and_qty | passed |
| test_remove_line_deletes_whole_line | passed |
| test_remove_line_drops_accumulated_quantity | passed |
| test_remove_line_empty_sku_raises_key_error | passed |
| test_remove_line_missing_sku_raises_key_error | passed |
| test_remove_line_returns_none | passed |
| test_remove_line_unknown_sku_raises_key_error | passed |
| test_remove_same_line_twice_raises_key_error | passed |
| test_repeated_sku_keeps_first_base_price | passed |
| test_same_sku_combined_quantity_reaches_tier | passed |
| test_same_sku_sums_quantities | passed |
| test_single_line_total | passed |
| test_unit_price_337_50_returns_269 | passed |
| test_unit_price_995_10_returns_895 | passed |
| test_unit_price_floors_half_cent_case_5_10 | passed |

Run them locally from this folder: `python -m unittest -v test_tier_pricing.py`.
