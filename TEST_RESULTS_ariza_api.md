# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_ariza_api.py`, the acceptance suite the task owner approved before any code was written (tsb69a567c7fd0).
- Run: docker sandbox, `python -m unittest -v test_ariza_api.py`.
- Result: 47 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_apps_are_independent | passed |
| test_assign_again_changes_assignee | passed |
| test_assign_done_409 | passed |
| test_assign_missing_404 | passed |
| test_assign_missing_with_invalid_body_422 | passed |
| test_assign_sets_assignee_in_progress | passed |
| test_assignee_length_bounds | passed |
| test_both_filters_combined | passed |
| test_create_app_returns_fastapi | passed |
| test_create_explicit_priority_high | passed |
| test_create_ids_increase | passed |
| test_create_priority_low | passed |
| test_create_returns_201_with_defaults | passed |
| test_done_again_409 | passed |
| test_done_in_progress_sets_done | passed |
| test_done_missing_404 | passed |
| test_done_open_409_not_assigned | passed |
| test_done_ticket_invalid_assign_body_422 | passed |
| test_empty_list_when_no_match | passed |
| test_get_missing_404 | passed |
| test_get_returns_ticket | passed |
| test_invalid_assign_changes_nothing | passed |
| test_invalid_create_changes_nothing | passed |
| test_invalid_note_changes_nothing | passed |
| test_invalid_priority_rejected | passed |
| test_invalid_query_values_422 | passed |
| test_list_order_priority_then_id | passed |
| test_module_app_is_fastapi | passed |
| test_module_app_serves_empty_list | passed |
| test_note_allowed_on_done_ticket | passed |
| test_note_length_bounds | passed |
| test_note_missing_404 | passed |
| test_notes_appended_in_order | passed |
| test_priority_filter | passed |
| test_reopen_done_resets_assignee_keeps_notes | passed |
| test_reopen_in_progress_409 | passed |
| test_reopen_missing_404 | passed |
| test_reopen_open_409 | passed |
| test_status_filter | passed |
| test_title_100_chars_accepted | passed |
| test_title_101_chars_rejected | passed |
| test_title_empty_rejected | passed |
| test_title_is_stripped | passed |
| test_title_missing_rejected | passed |
| test_title_padded_to_100_accepted | passed |
| test_title_whitespace_only_rejected | passed |
| test_title_wrong_type_rejected | passed |

Run them locally from this folder: `python -m unittest -v test_ariza_api.py`.
