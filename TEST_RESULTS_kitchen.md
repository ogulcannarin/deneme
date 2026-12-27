# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kitchen.py`, the acceptance suite the task owner approved before any code was written (tsc83e127e283d).
- Run: docker sandbox, `python -m unittest -v test_kitchen.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_dish_holds_fields | passed |
| test_dish_removed_when_any_listed_ingredient_is_out | passed |
| test_dish_removed_when_stock_reaches_zero | passed |
| test_dish_with_no_stock_of_an_ingredient_is_not_on_menu | passed |
| test_each_place_order_adds_one_queue_entry | passed |
| test_menu_lists_dishes_with_all_ingredients_in_stock | passed |
| test_order_needing_more_than_stock_is_refused | passed |
| test_order_subtracts_quantity_times_amount | passed |
| test_order_using_exactly_the_stock_is_allowed | passed |
| test_queue_entry_has_table_dish_and_prep | passed |
| test_queue_sorted_shortest_prep_first | passed |
| test_refused_order_changes_nothing | passed |
| test_shared_ingredient_removes_all_dishes_using_it | passed |
| test_shared_ingredient_runs_down_across_dishes | passed |
| test_single_person_pays_whole_bill | passed |
| test_split_into_equal_shares | passed |
| test_split_shares_sum_to_total | passed |

Run them locally from this folder: `python -m unittest -v test_kitchen.py`.
