# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_dry_cleaning_shop.py`, the acceptance suite the task owner approved before any code was written (ts4b02417d5f9a).
- Run: docker sandbox, `python -m unittest -v test_dry_cleaning_shop.py`.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_capacity_is_counted_per_delivery_day | passed |
| test_collect_marks_order_collected | passed |
| test_collect_unknown_id_raises_keyerror | passed |
| test_daily_report_earnings_and_count | passed |
| test_daily_report_empty_day | passed |
| test_daily_report_includes_urgent_fee | passed |
| test_delivery_day_uses_longest_turnaround | passed |
| test_moved_orders_keep_price | passed |
| test_negative_capacity_rejected | passed |
| test_negative_price_rejected | passed |
| test_order_exceeding_capacity_raises_valueerror | passed |
| test_order_filling_exact_capacity_accepted | passed |
| test_order_price_is_sum_of_garment_prices | passed |
| test_regular_order_has_no_fee | passed |
| test_rejected_order_is_not_recorded | passed |
| test_repeated_garment_counts_each | passed |
| test_report_follows_moved_orders | passed |
| test_single_garment_delivery_uses_its_turnaround | passed |
| test_unclaimed_after_delivery_passed_and_days | passed |
| test_unclaimed_excludes_collected | passed |
| test_unclaimed_not_counted_on_delivery_day | passed |
| test_unclaimed_not_yet_enough_days | passed |
| test_unknown_garment_type_raises_keyerror | passed |
| test_urgent_fee_added_as_percentage | passed |
| test_urgent_fits_without_moving | passed |
| test_urgent_larger_than_capacity_raises | passed |
| test_urgent_moves_most_recent_regular_orders | passed |
| test_urgent_order_delivered_on_placed_day | passed |
| test_urgent_skips_full_day_when_moving | passed |
| test_zero_capacity_is_allowed_but_takes_no_garment | passed |
| test_zero_days_counts_from_day_after_delivery | passed |
| test_zero_price_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_dry_cleaning_shop.py`.
