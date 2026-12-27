# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_restaurant_service.py`, the acceptance suite the task owner approved before any code was written (ts562306acfec0).
- Run: docker sandbox, `python -m unittest -v test_restaurant_service.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: changes_requested (OPEN OBJECTION: it was not resolved; the task owner decided to deliver).
  - `restaurant_service.py` line 83: The person said that dishes are removed automatically when stock hits zero. Kitchen.submit drains the stock but never takes out-of-stock dishes off the kitchen's menu, so those dishes stay orderable. Case: Menu with Pasta {flour:200} and Pizza {flour:300}, Kitchen(menu, {'flour':500}). Submit Pasta, Pasta, Pizza; flour is now 0. menu.names() still returns ['Pasta','Pizza'] instead of [].

| Test | Result |
|---|---|
| test_add_dish_records_name_prep_and_ingredients_in_menu_order | passed |
| test_depleted_shared_ingredient_removes_both_dishes | passed |
| test_dish_removed_when_any_ingredient_out | passed |
| test_empty_queue_gives_empty_list | passed |
| test_equal_prep_keeps_submission_order | passed |
| test_missing_ingredient_removes_dish | passed |
| test_no_removal_returns_empty_list | passed |
| test_queue_records_table_dish_and_menu_prep_time | passed |
| test_queue_sorted_shortest_prep_first | passed |
| test_repeated_dish_both_in_queue | passed |
| test_split_amounts_have_two_decimal_places | passed |
| test_split_cent_remainder_first_people_get_extra_cent | passed |
| test_split_cent_remainder_to_first_people | passed |
| test_split_equal_shares_for_three_people | passed |
| test_split_even_division | passed |
| test_split_one_person_gets_whole_bill | passed |
| test_split_seven_people_with_remainder_cents | passed |
| test_split_shares_sum_exactly_to_total | passed |
| test_stock_of_one_keeps_dish | passed |
| test_submit_subtracts_each_ingredient_amount | passed |
| test_submit_subtracts_from_shared_ingredient | passed |
| test_zero_stock_removes_dish_and_returns_its_name | passed |

Run them locally from this folder: `python -m unittest -v test_restaurant_service.py`.
