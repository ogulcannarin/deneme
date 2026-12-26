# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_lost_items.py`, the acceptance suite the task owner approved before any code was written (tsa0aeeb070339).
- Run: docker sandbox, `python -m unittest -v test_lost_items.py`.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python kayip_esya_api.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_create_gives_distinct_ids | passed |
| test_create_returns_201_with_id_description_and_not_delivered | passed |
| test_create_with_empty_description_gives_422 | passed |
| test_create_without_description_gives_422 | passed |
| test_deliver_sets_delivered_true_and_returns_200 | passed |
| test_deliver_twice_gives_409 | passed |
| test_deliver_unknown_id_gives_404 | passed |
| test_list_shows_delivered_item_with_delivered_true | passed |
| test_list_shows_recorded_item_with_its_fields | passed |
| test_program_data_is_not_kept_after_program_ends | passed |
| test_program_deliver_changes_status_shown_by_list | passed |
| test_program_empty_description_is_not_recorded | passed |
| test_program_list_shows_each_item_with_id_description_and_status | passed |
| test_program_search_shows_only_matching_items | passed |
| test_program_second_delivery_is_rejected_and_item_stays_delivered | passed |
| test_program_unknown_id_is_reported | passed |
| test_search_includes_delivered_items_with_flag | passed |
| test_search_is_case_insensitive_substring_of_description | passed |
| test_search_with_several_words_matches_description | passed |
| test_search_without_match_gives_no_items | passed |
| test_second_delivery_keeps_item_delivered_and_unchanged | passed |
| test_store_add_returns_new_item_not_delivered | passed |
| test_store_deliver_twice_raises_value_error | passed |
| test_store_deliver_unknown_id_raises_key_error | passed |

Run them locally from this folder: `python -m unittest -v test_lost_items.py`.
