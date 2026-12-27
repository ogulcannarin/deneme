# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_matching_engine.py`, the acceptance suite the task owner approved before any code was written (tsf4f0d16cf9a5).
- Run: docker sandbox, `python -m unittest -v test_matching_engine.py`.
- Result: 25 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_ask_book_sorted_ascending | passed |
| test_bid_book_aggregates_levels_descending | passed |
| test_buy_limit_rests_when_no_seller | passed |
| test_buy_meets_lowest_ask_first | passed |
| test_cancel_open_order_removes_it | passed |
| test_cancel_partially_filled_order_removes_remainder | passed |
| test_crossing_limit_fills_fully_at_resting_price | passed |
| test_empty_engine_state | passed |
| test_incoming_buy_partially_filled_rest_rests | passed |
| test_incoming_sell_id_recorded_as_sell_id | passed |
| test_limit_price_equal_to_opposite_price_executes | passed |
| test_limit_sell_walks_bid_levels_without_going_below_limit | passed |
| test_market_buy_walks_ask_levels | passed |
| test_market_order_on_empty_book_does_nothing | passed |
| test_market_remainder_is_discarded | passed |
| test_market_sell_walks_bid_levels | passed |
| test_non_crossing_limits_do_not_match | passed |
| test_remaining_of_fully_executed_resting_order_is_zero | passed |
| test_resting_sell_partially_filled | passed |
| test_sell_limit_rests_when_no_buyer | passed |
| test_sell_meets_highest_bid_first | passed |
| test_submit_returns_distinct_int_ids | passed |
| test_time_priority_for_buys | passed |
| test_time_priority_for_sells | passed |
| test_trades_in_execution_order | passed |

Run them locally from this folder: `python -m unittest -v test_matching_engine.py`.
