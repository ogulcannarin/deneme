# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_bulk_pricing.py`, the acceptance suite the task owner approved before any code was written (ts9c3379ba95cd).
- Run: docker sandbox, `python -m unittest -v test_bulk_pricing.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_discount_10_at_boundary | passed |
| test_discount_20_at_50 | passed |
| test_empty_sku_error | passed |
| test_floor_rounding | passed |
| test_line_discount_applied | passed |
| test_multiple_skus_summed | passed |
| test_negative_base_error | passed |
| test_no_discount_below_10 | passed |
| test_order_empty_total_zero | passed |
| test_qty_zero_error | passed |
| test_same_sku_keeps_first_base | passed |
| test_same_sku_sums_qty | passed |
| test_single_line | passed |
| test_zero_base_allowed | passed |

Run them locally from this folder: `python -m unittest -v test_bulk_pricing.py`.
