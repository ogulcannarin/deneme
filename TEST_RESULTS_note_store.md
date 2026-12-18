# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_note_store.py`, the acceptance suite the task owner approved before any code was written (ts85d151521aa0).
- Run: docker sandbox, `python -m unittest -v test_note_store.py`.
- Result: 45 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_all_empty_store_returns_empty_list | passed |
| test_all_returns_every_note_ordered_by_id | passed |
| test_blank_title_raises_value_error | passed |
| test_default_store_is_in_memory_and_usable | passed |
| test_delete_removes_note | passed |
| test_delete_unknown_raises_key_error | passed |
| test_file_path_persists_after_close | passed |
| test_first_id_is_one_and_ids_increase | passed |
| test_get_returns_shape_and_sorted_tags | passed |
| test_get_unknown_id_raises_key_error | passed |
| test_ids_never_reused_after_deleting_all | passed |
| test_ids_never_reused_after_deleting_highest | passed |
| test_invalid_tag_raises_value_error | passed |
| test_modules_export_public_names | passed |
| test_parse_query_empty_text_gives_empty_lists | passed |
| test_parse_query_keeps_duplicate_terms | passed |
| test_parse_query_keeps_order_of_appearance | passed |
| test_parse_query_lowercases_tags_and_words | passed |
| test_parse_query_phrase_is_one_word_item | passed |
| test_parse_query_splits_each_term_kind | passed |
| test_parse_query_unterminated_quote_raises | passed |
| test_quote_inside_term_is_ordinary | passed |
| test_search_empty_query_matches_all_notes | passed |
| test_search_example_query | passed |
| test_search_excluded_tag | passed |
| test_search_excluded_word_in_title_or_body | passed |
| test_search_invalid_quote_raises_value_error | passed |
| test_search_no_match_returns_empty_list | passed |
| test_search_phrase_substring | passed |
| test_search_required_tag | passed |
| test_search_requires_all_terms | passed |
| test_search_results_ascending | passed |
| test_search_tag_must_match_exactly | passed |
| test_search_word_case_insensitive_title_or_body | passed |
| test_search_word_is_substring | passed |
| test_tag_counts_counts_notes_per_tag | passed |
| test_tag_counts_omits_unused_tags | passed |
| test_tag_pattern_edges_accepted | passed |
| test_tags_stripped_lowercased_deduplicated | passed |
| test_title_is_stripped | passed |
| test_update_changes_only_given_fields | passed |
| test_update_empty_tags_list_removes_all_tags | passed |
| test_update_title_and_tags_replace | passed |
| test_update_unknown_id_raises_key_error | passed |
| test_update_validates_like_add | passed |

Run them locally from this folder: `python -m unittest -v test_note_store.py`.
