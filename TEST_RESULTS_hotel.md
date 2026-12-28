# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_hotel.py`, the acceptance suite the task owner approved before any code was written (ts97a10b571980).
- Run: docker sandbox, `python -m unittest -v test_hotel.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_book_checkout_not_after_checkin_raises | passed |
| test_book_returns_distinct_ids | passed |
| test_book_unknown_type_raises | passed |
| test_cancel_on_checkin_day_and_after | passed |
| test_cancel_releases_room | passed |
| test_cancel_unknown_id_raises | passed |
| test_checkout_day_is_free | passed |
| test_full_is_per_room_type | passed |
| test_full_type_refuses_booking | passed |
| test_monthly_revenue_month_limits | passed |
| test_monthly_revenue_nights_by_month | passed |
| test_monthly_revenue_penalty_in_cancel_month | passed |
| test_nightly_rate_season_edges | passed |
| test_nightly_rate_unknown_type_raises | passed |
| test_occupancy_50_boundary | passed |
| test_occupancy_80_and_90_bands | passed |
| test_occupancy_below_50_no_rise | passed |
| test_partial_overlap_refused | passed |
| test_penalty_bands_by_days | passed |
| test_penalty_percent_of_total | passed |
| test_price_fixed_at_booking | passed |
| test_rate_depends_on_own_type_occupancy | passed |

Run them locally from this folder: `python -m unittest -v test_hotel.py`.
