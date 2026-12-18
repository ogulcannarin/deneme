# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fifo_lots.py`, the acceptance suite the task owner approved before any code was written (ts48c678d79bd7).
- Run: docker sandbox, `python -m unittest -v test_fifo_lots.py`.
- Result: 46 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_appends_at_end | passed |
| test_adjust_negative_adds_loss | passed |
| test_adjust_negative_entire_stock_allowed | passed |
| test_adjust_negative_insufficient_rejected | passed |
| test_adjust_positive_adds_units_at_unit_cost | passed |
| test_adjust_positive_uses_tail_unit_cost | passed |
| test_adjust_positive_without_stock_valueerror | passed |
| test_adjust_unknown_sku_keyerror | passed |
| test_adjust_zero_rejected | passed |
| test_available_counts_units | passed |
| test_empty_queue_zero | passed |
| test_failed_receive_not_registered | passed |
| test_lot_exposes_qty_and_unit_cost | passed |
| test_lot_negative_qty_rejected | passed |
| test_lot_negative_unit_cost_rejected | passed |
| test_lot_zero_qty_rejected | passed |
| test_lot_zero_unit_cost_accepted | passed |
| test_lots_lists_remaining_oldest_first | passed |
| test_receive_registers_sku_in_report | passed |
| test_report_empty_ledger | passed |
| test_report_keeps_sku_after_full_ship | passed |
| test_report_keys_exact | passed |
| test_report_values_are_ints | passed |
| test_ship_accumulates_cogs | passed |
| test_ship_entire_stock_allowed | passed |
| test_ship_example_cost_and_remaining | passed |
| test_ship_insufficient_rejected_nothing_changes | passed |
| test_ship_sku_with_no_stock_valueerror | passed |
| test_ship_unknown_sku_keyerror | passed |
| test_sku_queues_are_separate | passed |
| test_take_lots_entire_stock_allowed | passed |
| test_take_lots_exact_first_lot | passed |
| test_take_lots_fifo_splits_oldest | passed |
| test_take_lots_negative_rejected_unchanged | passed |
| test_take_lots_over_available_rejected_unchanged | passed |
| test_take_lots_returns_lot_objects | passed |
| test_take_lots_zero_rejected_unchanged | passed |
| test_take_over_available_rejected_unchanged | passed |
| test_take_returns_total_cost | passed |
| test_transfer_creates_sku_in_other_ledger | passed |
| test_transfer_insufficient_changes_both_ledgers | passed |
| test_transfer_keeps_order_at_end | passed |
| test_transfer_moves_parts_with_costs | passed |
| test_transfer_not_counted_in_cogs_loss | passed |
| test_transfer_unknown_sku_keyerror | passed |
| test_value_sums_cost | passed |

Run them locally from this folder: `python -m unittest -v test_fifo_lots.py`.
