# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_person_card.py`, the acceptance suite the task owner approved before any code was written (tsaede3463882d).
- Run: docker sandbox, `python -m unittest -v test_person_card.py`.
- Result: 38 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_contact_blank_name_rejected | passed |
| test_contact_fields_and_equality | passed |
| test_contact_id_negative_rejected | passed |
| test_contact_id_one_accepted | passed |
| test_contact_id_zero_rejected | passed |
| test_contact_name_newline_rejected | passed |
| test_contact_name_pipe_rejected | passed |
| test_contact_phone_invalid_forms | passed |
| test_contact_phone_valid_forms | passed |
| test_export_equals_dump | passed |
| test_import_invalid_text_keeps_repo | passed |
| test_import_replaces_contents | passed |
| test_load_invalid_record_rejected | passed |
| test_load_non_integer_id_rejected | passed |
| test_load_repeated_id_rejected | passed |
| test_load_wrong_field_count_rejected | passed |
| test_register_duplicate_phone_rejected | passed |
| test_register_first_id_is_one | passed |
| test_register_id_is_max_plus_one | passed |
| test_register_invalid_name_rejected | passed |
| test_rename_changes_name | passed |
| test_rename_invalid_name_rejected | passed |
| test_rename_missing_keyerror | passed |
| test_repo_add_duplicate_id_rejected | passed |
| test_repo_add_then_get | passed |
| test_repo_all_sorted_by_id | passed |
| test_repo_dump_empty | passed |
| test_repo_dump_format | passed |
| test_repo_get_missing_keyerror | passed |
| test_repo_load_empty_text | passed |
| test_repo_load_roundtrip | passed |
| test_repo_remove_deletes | passed |
| test_repo_remove_missing_keyerror | passed |
| test_repo_update_missing_keyerror | passed |
| test_repo_update_replaces | passed |
| test_search_prefix_case_insensitive_sorted | passed |
| test_search_ties_sorted_by_id | passed |
| test_service_stores_repo | passed |

Run them locally from this folder: `python -m unittest -v test_person_card.py`.
