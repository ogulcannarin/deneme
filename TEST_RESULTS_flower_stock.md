# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_flower_stock.py`, the acceptance suite the task owner approved before any code was written (tsdecb27a13312).
- Run: docker sandbox, `python -m unittest -v test_flower_stock.py`.
- Result: 44 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python florist_cli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_about_to_wilt_excludes_later_batches | passed |
| test_about_to_wilt_includes_limit_day | passed |
| test_add_batch_returns_int_id | passed |
| test_days_left_is_arrival_plus_shelf_minus_today | passed |
| test_days_left_lists_each_batch | passed |
| test_days_left_omits_used_up_batch | passed |
| test_days_left_sorted_ascending | passed |
| test_define_then_get_returns_parts | passed |
| test_deliveries_on_lists_orders_of_that_day | passed |
| test_get_unknown_recipe_raises_keyerror | passed |
| test_mark_delivered_oldest_first_returns_profit | passed |
| test_mark_delivered_short_refused_nothing_changed | passed |
| test_mark_delivered_skips_expired | passed |
| test_month_earnings_adds_delivered_orders | passed |
| test_month_earnings_calendar_month_edges | passed |
| test_month_earnings_empty_month_zero | passed |
| test_month_earnings_ignores_undelivered_order | passed |
| test_month_earnings_sales_minus_cost | passed |
| test_order_accepted_when_stock_short | passed |
| test_order_does_not_change_stock | passed |
| test_order_unknown_bouquet_raises_keyerror | passed |
| test_program_expired_sale_refused | passed |
| test_program_keeps_batches_between_starts | passed |
| test_program_order_delivery_and_earnings | passed |
| test_program_refused_sale_changes_nothing | passed |
| test_program_sale_shows_profit | passed |
| test_program_wilting_uses_typed_days | passed |
| test_recipe_kept_in_file | passed |
| test_sell_only_expired_refused | passed |
| test_sell_returns_price_minus_flower_cost | passed |
| test_sell_short_stock_refused_nothing_changed | passed |
| test_sell_skips_expired_batches | passed |
| test_sell_takes_recipe_flowers_from_stock | passed |
| test_sell_unknown_bouquet_raises_keyerror | passed |
| test_sell_uses_oldest_batch_first | passed |
| test_shop_records_kept_in_file | passed |
| test_stock_kept_in_file | passed |
| test_use_flowers_exact_stock_allowed | passed |
| test_use_flowers_oldest_first_and_cost | passed |
| test_use_flowers_one_day_left_is_usable | passed |
| test_use_flowers_only_expired_refused | passed |
| test_use_flowers_short_stock_refused_nothing_changed | passed |
| test_use_flowers_skips_expired_batch | passed |
| test_use_flowers_zero_days_left_not_usable | passed |

Run them locally from this folder: `python -m unittest -v test_flower_stock.py`.
