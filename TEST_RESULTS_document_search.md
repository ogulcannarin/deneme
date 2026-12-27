# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_document_search.py`, the acceptance suite the task owner approved before any code was written (ts8567a7d7f964).
- Run: docker sandbox, `python -m unittest -v test_document_search.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_added_document_is_found | passed |
| test_dotless_capital_i_folds_to_dotless_i | passed |
| test_large_collection_gives_exact_results | passed |
| test_more_occurrences_rank_first | passed |
| test_phrase_combined_with_plain_word | passed |
| test_phrase_in_wrong_order_does_not_match | passed |
| test_phrase_matches_adjacent_words_in_order | passed |
| test_phrase_search_ignores_case | passed |
| test_query_word_order_does_not_matter | passed |
| test_rarer_word_ranks_higher | passed |
| test_removed_document_disappears | passed |
| test_removed_document_not_found_by_phrase | passed |
| test_search_on_empty_engine_returns_empty_list | passed |
| test_several_words_need_all_of_them | passed |
| test_turkish_dotted_capital_i_folds_to_i | passed |
| test_whole_words_only_no_substring_match | passed |

Run them locally from this folder: `python -m unittest -v test_document_search.py`.
