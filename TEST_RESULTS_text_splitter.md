# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_text_splitter.py`, the acceptance suite the task owner approved before any code was written (tsf25f896fc124).
- Run: docker sandbox, `python -m unittest -v test_text_splitter.py`.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_sentences_drops_empty | passed |
| test_sentences_keeps_terminator | passed |
| test_sentences_returns_list_of_str | passed |
| test_sentences_splits_after_each_terminator | passed |
| test_sentences_strips_surrounding_whitespace | passed |
| test_summary_avg_is_zero_without_words | passed |
| test_summary_avg_word_length_is_float | passed |
| test_summary_avg_word_length_rounded_to_two_decimals | passed |
| test_summary_has_exact_keys | passed |
| test_summary_sentences_count_matches_sentences | passed |
| test_summary_words_count_matches_words | passed |
| test_words_drops_parts_empty_after_strip | passed |
| test_words_keeps_interior_punctuation | passed |
| test_words_keeps_original_order | passed |
| test_words_returns_list_of_str | passed |
| test_words_splits_on_any_whitespace | passed |
| test_words_strips_each_punctuation_char | passed |

Run them locally from this folder: `python -m unittest -v test_text_splitter.py`.
