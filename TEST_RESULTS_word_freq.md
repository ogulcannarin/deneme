# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_word_freq.py`, the acceptance suite the task owner approved before any code was written (ts0431b97ae3e7).
- Run: docker sandbox, `python -m unittest -v test_word_freq.py`.
- Result: 13 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_case_insensitive_counting | passed |
| test_equal_counts_sorted_alphabetically | passed |
| test_fewer_words_than_n_returns_all | passed |
| test_n_below_one_raises_value_error | passed |
| test_n_equal_distinct_count_returns_all | passed |
| test_n_equal_one_is_accepted | passed |
| test_non_ascii_letters_form_words | passed |
| test_non_letters_are_separators | passed |
| test_returns_top_n_pairs_in_order | passed |
| test_sorted_by_count_then_alphabetically | passed |
| test_text_without_words_returns_empty_list | passed |
| test_turkish_capital_dotted_i_split_then_lowered | passed |
| test_words_returned_lowercase | passed |

Run them locally from this folder: `python -m unittest -v test_word_freq.py`.
