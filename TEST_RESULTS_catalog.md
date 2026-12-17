# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_catalog.py`, the acceptance suite the task owner approved before any code was written (ts23da308139ab).
- Run: docker sandbox, `python -m unittest -v test_catalog.py`.
- Result: 86 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_5000_rows_accepted | passed |
| test_add_item_distinct_limit | passed |
| test_add_item_merges_quantity | passed |
| test_add_item_not_draft | passed |
| test_add_item_qty_limit_accumulated | passed |
| test_add_retired_rejected | passed |
| test_available_expiry_boundary | passed |
| test_available_subtracts_reservation | passed |
| test_bad_rows_drop_only_own_order | passed |
| test_bad_rows_reported_lines | passed |
| test_blank_lines_counted | passed |
| test_cancel_from_draft | passed |
| test_cancel_paid_refund_total | passed |
| test_cancel_placed_refund_zero_releases | passed |
| test_confirm_all_or_nothing_partial_drop | passed |
| test_confirm_dropped_order_false | passed |
| test_confirm_makes_permanent | passed |
| test_confirm_unknown_false | passed |
| test_coupon_min_total | passed |
| test_coupon_percent_after_line_discount | passed |
| test_coupon_valid_until_edge | passed |
| test_coupon_vs_gold_cheaper_applies | passed |
| test_coupon_wins_tie | passed |
| test_create_numbers_sequential | passed |
| test_daily_revenue_excludes_cancelled | passed |
| test_daily_revenue_utc3_boundary | passed |
| test_dropped_order_consumes_no_number | passed |
| test_duplicate_sku_rejected | passed |
| test_each_line_discount_floored | passed |
| test_entries_copies_and_fields | passed |
| test_errors_in_line_order | passed |
| test_failed_place_not_recorded | passed |
| test_fee_per_500g_above_1000 | passed |
| test_fee_splits_boxes_over_30000 | passed |
| test_free_shipping_threshold_and_cities | passed |
| test_get_returns_fields | passed |
| test_get_returns_order | passed |
| test_get_unknown_sku_keyerror | passed |
| test_gold_extra_three_percent | passed |
| test_hash_is_hex_sha256 | passed |
| test_header_must_match | passed |
| test_insufficient_stock_changes_nothing | passed |
| test_insufficient_stock_first_line | passed |
| test_invalid_transitions | passed |
| test_line_discount_boundaries | passed |
| test_line_discounts_do_not_combine | passed |
| test_low_stock_strict_threshold | passed |
| test_more_than_5000_rows_rejected | passed |
| test_no_gold_for_standard | passed |
| test_order_initial_fields | passed |
| test_pack_ship_deliver | passed |
| test_pay_after_drop_keeps_placed | passed |
| test_pay_makes_permanent_and_sets_paid_at | passed |
| test_place_empty_valueerror | passed |
| test_place_freezes_prices_and_totals | passed |
| test_place_insufficient_stock_leaves_draft | passed |
| test_plain_price_and_vat | passed |
| test_price_bounds_inclusive | passed |
| test_price_result_keys_and_integer_values | passed |
| test_receive_rejects_qty_below_one | passed |
| test_release_after_drop_false | passed |
| test_release_returns_reserved_quantity | passed |
| test_release_unknown_false | passed |
| test_reservation_drops_at_900 | passed |
| test_reserve_earliest_expiry_first | passed |
| test_reserve_several_skus_for_order | passed |
| test_retire_keeps_existing_order | passed |
| test_retire_keeps_product | passed |
| test_retire_unknown_keyerror | passed |
| test_rows_grouped_into_orders | passed |
| test_same_lot_adds_quantity | passed |
| test_same_lot_other_expiry_rejected | passed |
| test_same_request_id_returns_first_order | passed |
| test_search_case_insensitive_sorted | passed |
| test_set_price_changes_and_checks_bounds | passed |
| test_set_price_unknown_keyerror | passed |
| test_sku_format_rejected | passed |
| test_skus_sorted | passed |
| test_state_changes_logged_failures_not_logged | passed |
| test_top_products_delivered_only | passed |
| test_top_products_ties_by_sku | passed |
| test_unknown_order_keyerror | passed |
| test_vat_rounds_to_nearest | passed |
| test_verify_detects_tampering | passed |
| test_verify_intact | passed |
| test_weight_bounds_inclusive | passed |

Run them locally from this folder: `python -m unittest -v test_catalog.py`.
