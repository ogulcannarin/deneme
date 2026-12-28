# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_yol_masrafi.py`, the acceptance suite the task owner approved before any code was written (ts0de7d437f2dd).
- Run: docker sandbox, `python -m unittest -v test_yol_masrafi.py`.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_adjacent_stops_ride_is_accepted | passed |
| test_alighting_before_boarding_raises | passed |
| test_alighting_equal_to_boarding_raises | passed |
| test_alighting_stop_not_on_route_raises | passed |
| test_amounts_rounded_to_two_decimals_per_person | passed |
| test_boarding_stop_not_on_route_raises | passed |
| test_cost_proportional_to_segment_km | passed |
| test_empty_segment_cost_is_not_paid | passed |
| test_equal_share_per_segment_not_by_km | passed |
| test_passenger_sums_shares_of_all_segments | passed |
| test_returns_dict_keyed_by_passenger_name | passed |
| test_segment_shared_only_by_people_aboard | passed |
| test_single_passenger_full_route | passed |

Run them locally from this folder: `python -m unittest -v test_yol_masrafi.py`.
