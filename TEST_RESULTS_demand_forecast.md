# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_demand_forecast.py`, the acceptance suite the task owner approved before any code was written (ts01d841a66be7).
- Run: docker sandbox, `python -m unittest -v test_demand_forecast.py`.
- Result: 23 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_all_products_checked_in_one_call | passed |
| test_average_over_whole_history | passed |
| test_average_uses_last_window_days | passed |
| test_average_window_of_one_day | passed |
| test_each_call_produces_alerts_again | passed |
| test_exactly_zero_margin_orders_today | passed |
| test_factor_below_one_for_quiet_period | passed |
| test_factor_is_ratio_of_same_period_to_yearly_average | passed |
| test_factor_one_when_same_as_average | passed |
| test_forecast_default_seasonal_is_one | passed |
| test_forecast_multiplies_by_seasonal_factor | passed |
| test_forecast_with_factor_from_earlier_data | passed |
| test_fraction_is_rounded_down | passed |
| test_larger_window_flags_more_products | passed |
| test_lead_time_is_subtracted | passed |
| test_negative_margin_orders_today | passed |
| test_no_products_gives_empty_list | passed |
| test_one_and_a_half_days_gives_one | passed |
| test_order_after_days_left_minus_lead_time | passed |
| test_product_expiring_exactly_within_days_is_flagged | passed |
| test_product_one_day_beyond_limit_not_flagged | passed |
| test_seasonal_forecast_moves_order_earlier | passed |
| test_zero_days_flags_only_today | passed |

Run them locally from this folder: `python -m unittest -v test_demand_forecast.py`.
