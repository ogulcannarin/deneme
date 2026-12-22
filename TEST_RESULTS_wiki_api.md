# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_wiki_api.py`, the acceptance suite the task owner approved before any code was written (ts9dade00ab0d7).
- Run: docker sandbox, `python -m unittest -v test_wiki_api.py`.
- Result: 42 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_body_only_change_adds_revision | passed |
| test_create_app_returns_fastapi | passed |
| test_create_returns_201_with_exact_fields | passed |
| test_delete_missing_page_is_404 | passed |
| test_delete_removes_page_and_history | passed |
| test_delete_returns_204_without_body | passed |
| test_each_call_gives_empty_independent_storage | passed |
| test_empty_body_is_accepted | passed |
| test_existing_page_gets_new_revision_with_200 | passed |
| test_get_missing_page_is_404 | passed |
| test_get_returns_current_page | passed |
| test_invalid_slug_on_delete_is_page_not_found | passed |
| test_invalid_slug_on_get_is_page_not_found | passed |
| test_invalid_slug_on_revert_is_page_not_found | passed |
| test_invalid_slugs_are_rejected_by_put | passed |
| test_missing_body_is_422 | passed |
| test_missing_revision_is_404 | passed |
| test_missing_title_is_422 | passed |
| test_module_app_is_fastapi_serving_pages | passed |
| test_non_text_body_is_422 | passed |
| test_pages_list_empty | passed |
| test_pages_list_sorted_by_slug | passed |
| test_revert_adds_new_revision_keeping_history | passed |
| test_revert_missing_page_is_404 | passed |
| test_revert_missing_page_with_missing_revision_says_page_not_found | passed |
| test_revert_missing_revision_is_404 | passed |
| test_revert_to_identical_content_adds_nothing | passed |
| test_revision_detail | passed |
| test_revision_numbers_increase_by_one | passed |
| test_revisions_list_oldest_first | passed |
| test_revisions_of_missing_page_is_404 | passed |
| test_search_counts_spaces_in_q | passed |
| test_search_empty_or_missing_q_is_422 | passed |
| test_search_matches_title_or_body_ignoring_case | passed |
| test_search_no_match_is_empty_list | passed |
| test_search_q_minimum_two_characters | passed |
| test_search_uses_current_revision_only | passed |
| test_slug_longer_than_50_is_rejected | passed |
| test_slug_of_exactly_50_characters_is_accepted | passed |
| test_title_length_limits | passed |
| test_unchanged_put_keeps_revision | passed |
| test_valid_slugs_are_accepted | passed |

Run them locally from this folder: `python -m unittest -v test_wiki_api.py`.
