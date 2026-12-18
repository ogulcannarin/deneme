# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_change_maker.py`, the acceptance suite the task owner approved before any code was written (ts58093d60f594).
- Run: docker sandbox, `python -m unittest -v test_change_maker.py`.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_exact_total_of_stock_allowed | passed |
| test_fewest_coins_not_greedy | passed |
| test_impossible_amount_gives_none | passed |
| test_matches_brute_force_minimal_and_tie | passed |
| test_negative_amount_raises | passed |
| test_negative_count_raises | passed |
| test_negative_denomination_raises | passed |
| test_only_positive_counts_returned | passed |
| test_pay_adds_given_coins_before_change | passed |
| test_pay_change_impossible_raises_and_leaves_till_unchanged | passed |
| test_pay_change_tie_prefers_larger_denominations | passed |
| test_pay_exact_amount_returns_empty_dict | passed |
| test_pay_less_than_price_raises_and_leaves_till_unchanged | passed |
| test_pay_returns_change_and_deducts_it | passed |
| test_respects_stock_counts | passed |
| test_result_sums_to_amount_within_stock | passed |
| test_stock_omits_zero_counts | passed |
| test_stock_returns_copy | passed |
| test_thousands_amount_is_handled | passed |
| test_tie_prefers_larger_denominations | passed |
| test_till_init_copies_input | passed |
| test_till_init_negative_count_raises | passed |
| test_till_init_zero_denomination_raises | passed |
| test_total_below_amount_gives_none | passed |
| test_zero_amount_gives_empty_dict | passed |
| test_zero_amount_with_empty_stock_gives_empty_dict | passed |
| test_zero_count_accepted | passed |
| test_zero_denomination_raises | passed |

Run them locally from this folder: `python -m unittest -v test_change_maker.py`.
