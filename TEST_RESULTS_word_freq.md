# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_word_freq.py`, the acceptance suite the task owner approved before any code was written (ts1392e42896e8).
- Run: docker sandbox, `python -m unittest -v test_word_freq.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_comparison_is_case_insensitive_and_lowercase | passed |
| test_counts_and_returns_top_n | passed |
| test_equal_counts_sorted_alphabetically | passed |
| test_exactly_n_distinct_words_returns_all | passed |
| test_fewer_distinct_words_than_n_returns_all | passed |
| test_n_negative_raises_value_error | passed |
| test_n_one_is_accepted | passed |
| test_n_zero_raises_value_error | passed |
| test_non_ascii_letters_form_words | passed |
| test_returns_list_of_tuples_with_int_counts | passed |
| test_sorted_by_count_descending | passed |
| test_text_without_words_returns_empty_list | passed |
| test_truncates_to_n_most_frequent | passed |
| test_word_is_maximal_run_of_letters | passed |

Run them locally from this folder: `python -m unittest -v test_word_freq.py`.
