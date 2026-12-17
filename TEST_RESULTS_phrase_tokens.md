# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_phrase_tokens.py`, the acceptance suite the task owner approved before any code was written (tsb77d3ca1d26a).
- Run: docker sandbox, `python -m unittest -v test_phrase_tokens.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_sentences_cuts_after_period_exclamation_question | passed |
| test_sentences_does_not_split_on_other_characters | passed |
| test_sentences_drops_empty_sentences | passed |
| test_sentences_empty_text_gives_empty_list | passed |
| test_sentences_keeps_trailing_text_without_terminator | passed |
| test_sentences_strips_surrounding_whitespace | passed |
| test_summary_avg_rounded_to_two_decimals | passed |
| test_summary_avg_uses_stripped_words | passed |
| test_summary_avg_word_length_is_mean_of_word_lengths | passed |
| test_summary_counts_one_sentence | passed |
| test_summary_counts_words_and_sentences | passed |
| test_summary_empty_text | passed |
| test_summary_has_exactly_the_three_keys | passed |
| test_summary_no_words_gives_zero_average | passed |
| test_words_drops_parts_that_become_empty | passed |
| test_words_empty_or_blank_text_gives_empty_list | passed |
| test_words_keeps_inner_punctuation | passed |
| test_words_keeps_repeated_words | passed |
| test_words_splits_on_tabs_and_newlines | passed |
| test_words_splits_on_whitespace_in_order | passed |
| test_words_strips_each_listed_punctuation_character | passed |
| test_words_strips_leading_and_trailing_punctuation | passed |

Run them locally from this folder: `python -m unittest -v test_phrase_tokens.py`.
