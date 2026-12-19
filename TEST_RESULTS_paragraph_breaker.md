# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_paragraph_breaker.py`, the acceptance suite the task owner approved before any code was written (ts77f186a25164).
- Run: docker sandbox, `python -m unittest -v test_paragraph_breaker.py`.
- Result: 28 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_empty_list_costs_zero | passed |
| test_empty_list_gives_empty_list | passed |
| test_empty_list_gives_empty_list | passed |
| test_empty_list_with_bad_width_raises | passed |
| test_empty_word_raises | passed |
| test_example_cost_is_ten | passed |
| test_example_from_request | passed |
| test_example_gap_widening | passed |
| test_full_lines_cost_nothing | passed |
| test_gaps_differ_by_at_most_one_wider_first | passed |
| test_justify_empty_word_raises | passed |
| test_justify_whitespace_word_raises | passed |
| test_justify_width_below_one_raises | passed |
| test_justify_word_longer_than_width_raises | passed |
| test_last_line_costs_nothing | passed |
| test_line_exactly_width_is_allowed | passed |
| test_lines_within_width_and_keep_word_order | passed |
| test_matches_brute_force_optimum_with_tie_breaks | passed |
| test_no_worse_than_greedy_on_long_paragraph | passed |
| test_non_last_lines_have_exact_width | passed |
| test_same_breaks_as_break_lines | passed |
| test_single_word_and_last_line_unchanged | passed |
| test_single_word_line | passed |
| test_whitespace_word_raises | passed |
| test_wider_gap_on_left_exact_output | passed |
| test_width_below_one_raises | passed |
| test_width_one_puts_each_word_alone | passed |
| test_word_longer_than_width_raises | passed |

Run them locally from this folder: `python -m unittest -v test_paragraph_breaker.py`.
