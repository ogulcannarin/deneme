# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_order_flow.py`, the acceptance suite the task owner approved before any code was written (ts5d51466c89e4).
- Run: docker sandbox, `python -m unittest -v test_order_flow.py`.
- Result: 48 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_cancel_cancelled_raises_order_error | passed |
| test_cancel_created_sets_cancelled_refunds_nothing | passed |
| test_cancel_failed_leaves_unchanged | passed |
| test_cancel_paid_refunds_total | passed |
| test_cancel_partially_shipped_raises_order_error | passed |
| test_empty_items_raises_value_error | passed |
| test_full_return_sets_returned | passed |
| test_history_not_duplicated_on_partial_ship | passed |
| test_history_records_each_change | passed |
| test_history_starts_created | passed |
| test_negative_price_raises_value_error | passed |
| test_negative_quantity_raises_value_error | passed |
| test_new_order_status_is_created | passed |
| test_order_error_is_specific_exception | passed |
| test_partial_return_in_partially_shipped_keeps_status | passed |
| test_partial_return_keeps_status | passed |
| test_pay_exact_total_sets_paid | passed |
| test_pay_float_equal_total_accepted | passed |
| test_pay_when_cancelled_raises_order_error | passed |
| test_pay_when_paid_raises_order_error | passed |
| test_pay_wrong_amount_leaves_order_unchanged | passed |
| test_pay_wrong_amount_raises_value_error | passed |
| test_quantity_one_accepted | passed |
| test_refunded_starts_zero | passed |
| test_reship_returned_units_counts_against_ordered | passed |
| test_return_counts_only_unreturned | passed |
| test_return_failed_leaves_unchanged | passed |
| test_return_in_paid_raises_order_error | passed |
| test_return_more_than_shipped_raises_value_error | passed |
| test_return_refunds_unit_price | passed |
| test_return_unknown_sku_raises_key_error | passed |
| test_return_zero_qty_raises_value_error | passed |
| test_returned_order_cannot_be_returned_again | passed |
| test_ship_all_units_sets_shipped | passed |
| test_ship_counts_earlier_shipments | passed |
| test_ship_exact_ordered_quantity_allowed | passed |
| test_ship_failed_call_leaves_order_unchanged | passed |
| test_ship_in_created_raises_order_error | passed |
| test_ship_negative_qty_raises_value_error | passed |
| test_ship_over_ordered_raises_value_error | passed |
| test_ship_partial_sets_partially_shipped | passed |
| test_ship_unknown_sku_raises_key_error | passed |
| test_ship_when_shipped_raises_order_error | passed |
| test_ship_zero_qty_raises_value_error | passed |
| test_status_is_read_only | passed |
| test_total_sums_quantity_times_price | passed |
| test_zero_price_accepted | passed |
| test_zero_quantity_raises_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_order_flow.py`.
