# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_interval_merge.py`, the acceptance suite the task owner approved before any code was written (ts2f74a152da8d).
- Run: docker sandbox, `python -m unittest -v test_interval_merge.py`.
- Result: 12 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_chain_of_overlaps_merges_into_one | passed |
| test_contained_interval_absorbed | passed |
| test_empty_input_gives_empty_list | passed |
| test_invalid_interval_among_valid_raises | passed |
| test_non_touching_intervals_stay_separate | passed |
| test_overlapping_intervals_merge | passed |
| test_result_independent_of_input_order | passed |
| test_result_sorted_by_start | passed |
| test_single_interval_returned_unchanged | passed |
| test_start_equal_to_end_is_accepted | passed |
| test_start_greater_than_end_raises_value_error | passed |
| test_touching_intervals_merge | passed |

Run them locally from this folder: `python -m unittest -v test_interval_merge.py`.
