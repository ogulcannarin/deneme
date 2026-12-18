# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_fx_paths.py`, the acceptance suite the task owner approved before any code was written (ts0df72e3a9cde).
- Run: docker sandbox, `python -m unittest -v test_fx_paths.py`.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_arbitrage_found_three_currencies | passed |
| test_best_of_multiple_routes | passed |
| test_direct_rate_is_only_route | passed |
| test_duplicate_highest_on_middle_hop | passed |
| test_duplicate_highest_rate_used_for_arbitrage | passed |
| test_duplicate_pair_uses_highest_rate | passed |
| test_empty_rates_raises_keyerror | passed |
| test_empty_rates_returns_none | passed |
| test_example_two_hop_beats_direct | passed |
| test_lower_duplicate_gives_no_arbitrage | passed |
| test_no_arbitrage_consistent_rates | passed |
| test_no_route_raises_valueerror | passed |
| test_nonpositive_rate_raises_valueerror | passed |
| test_nonpositive_rate_raises_valueerror_arbitrage | passed |
| test_rate_is_one_directional | passed |
| test_route_does_not_revisit_currency | passed |
| test_route_starts_ends_and_product_matches | passed |
| test_self_rate_above_one_is_cycle | passed |
| test_self_rate_exactly_one_is_not_arbitrage | passed |
| test_single_rate_below_one_returns_none | passed |
| test_source_equals_target_returns_one | passed |
| test_source_equals_target_unknown_currency | passed |
| test_tiny_positive_rate_accepted | passed |
| test_tolerance_just_above_is_arbitrage | passed |
| test_tolerance_just_below_is_not_arbitrage | passed |
| test_two_currency_cycle_found | passed |
| test_unknown_source_raises_keyerror | passed |
| test_unknown_target_raises_keyerror | passed |

Run them locally from this folder: `python -m unittest -v test_fx_paths.py`.
