# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_stock_lots.py`, the acceptance suite the task owner approved before any code was written (ts2bc9cab56199).
- Run: docker sandbox, `python -m unittest -v test_stock_lots.py`.
- Result: 44 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_appends_at_end | passed |
| test_adjust_negative_adds_loss_fifo | passed |
| test_adjust_negative_exact_stock_allowed | passed |
| test_adjust_negative_insufficient_raises_unchanged | passed |
| test_adjust_positive_uses_newest_on_hand_lot_cost | passed |
| test_adjust_positive_with_no_lot_on_hand_raises | passed |
| test_adjust_unknown_sku_raises_keyerror | passed |
| test_adjust_zero_raises | passed |
| test_available_counts_units | passed |
| test_empty_queue_available_zero_value_zero | passed |
| test_example_ship_cost_and_remaining | passed |
| test_lot_accepts_qty_one_and_zero_cost | passed |
| test_lot_rejects_negative_qty | passed |
| test_lot_rejects_negative_unit_cost | passed |
| test_lot_rejects_zero_qty | passed |
| test_lot_stores_qty_and_unit_cost | passed |
| test_lots_lists_pairs_oldest_first | passed |
| test_names_work_together | passed |
| test_receive_adds_new_lot_to_sku_queue | passed |
| test_receive_invalid_qty_raises_and_registers_nothing | passed |
| test_receive_negative_cost_raises | passed |
| test_report_empty_ledger | passed |
| test_report_includes_every_sku_ever_seen_with_four_keys | passed |
| test_ship_cost_accumulates_in_cogs | passed |
| test_ship_exact_stock_allowed | passed |
| test_ship_insufficient_raises_and_changes_nothing | passed |
| test_ship_unknown_sku_raises_keyerror | passed |
| test_ship_zero_raises | passed |
| test_skus_have_separate_queues | passed |
| test_take_lots_exact_available_empties | passed |
| test_take_lots_negative_raises | passed |
| test_take_lots_oldest_first_splitting | passed |
| test_take_lots_over_available_raises_unchanged | passed |
| test_take_lots_zero_raises_and_keeps_queue | passed |
| test_take_over_available_raises | passed |
| test_take_returns_total_cost | passed |
| test_take_zero_raises | passed |
| test_transfer_creates_queue_in_other | passed |
| test_transfer_does_not_change_cogs_or_loss | passed |
| test_transfer_insufficient_changes_nothing_in_either | passed |
| test_transfer_moves_pieces_keeping_costs_and_order | passed |
| test_transfer_unknown_sku_keyerror | passed |
| test_transfer_zero_raises | passed |
| test_value_sums_remaining | passed |

Run them locally from this folder: `python -m unittest -v test_stock_lots.py`.
