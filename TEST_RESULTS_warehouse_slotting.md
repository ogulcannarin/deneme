# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_warehouse_slotting.py`, the acceptance suite the task owner approved before any code was written (tsa2c65f85c71a).
- Run: docker sandbox, `python -m unittest -v test_warehouse_slotting.py`.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_first_fitting_shelf_in_list_chosen | passed |
| test_no_shelf_fits_raises_value_error | passed |
| test_pick_exact_stock_allowed | passed |
| test_pick_quantity_exceeding_stock_raises | passed |
| test_pick_quantity_one_returns_earliest | passed |
| test_pick_removes_taken_products_from_shelves | passed |
| test_pick_returns_only_shelves_involved | passed |
| test_pick_returns_shelves_sorted_by_id | passed |
| test_pick_sorts_shelves_by_id_not_weight | passed |
| test_pick_sorts_three_shelves_by_id | passed |
| test_pick_takes_earliest_expiry_first | passed |
| test_place_returns_shelf_holding_product | passed |
| test_place_updates_totals | passed |
| test_placements_accumulate_on_shelf | passed |
| test_volume_exactly_at_limit_accepted | passed |
| test_volume_over_limit_moves_to_next_shelf | passed |
| test_volume_over_limit_on_single_shelf_rejected | passed |
| test_weight_exactly_at_limit_accepted | passed |
| test_weight_over_limit_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_warehouse_slotting.py`.
