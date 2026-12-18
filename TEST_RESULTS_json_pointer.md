# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_json_pointer.py`, the acceptance suite the task owner approved before any code was written (ts0735aa7693fd).
- Run: docker sandbox, `python -m unittest -v test_json_pointer.py`.
- Result: 55 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_invalid_tilde_escape_raises_value_error | passed |
| test_pointers_container_before_children | passed |
| test_pointers_dict_insertion_order | passed |
| test_pointers_empty_containers_listed | passed |
| test_pointers_empty_document_and_scalar | passed |
| test_pointers_escape_slash | passed |
| test_pointers_escape_tilde | passed |
| test_pointers_escape_tilde_and_slash | passed |
| test_pointers_example_from_request | passed |
| test_pointers_list_order_by_index | passed |
| test_pointers_round_trip_with_resolve | passed |
| test_remove_dict_key_returns_new_document | passed |
| test_remove_escaped_key | passed |
| test_remove_last_list_item | passed |
| test_remove_list_index_out_of_range_raises_index_error | passed |
| test_remove_list_item_shifts_later_items_left | passed |
| test_remove_list_leading_zero_raises_index_error | passed |
| test_remove_missing_dict_key_raises_key_error | passed |
| test_remove_nested_key | passed |
| test_remove_pointer_without_leading_slash_raises_value_error | passed |
| test_remove_returns_new_document_input_unchanged | passed |
| test_remove_root_pointer_raises_value_error | passed |
| test_remove_through_number_raises_key_error | passed |
| test_resolve_dict_key | passed |
| test_resolve_empty_pointer_returns_whole_document | passed |
| test_resolve_list_index_leading_zero_raises_index_error | passed |
| test_resolve_list_index_out_of_range_raises_index_error | passed |
| test_resolve_list_index_zero | passed |
| test_resolve_list_non_decimal_token_raises_index_error | passed |
| test_resolve_missing_dict_key_raises_key_error | passed |
| test_resolve_nested_value | passed |
| test_resolve_pointer_without_leading_slash_raises_value_error | passed |
| test_resolve_step_into_number_raises_key_error | passed |
| test_resolve_step_into_string_raises_key_error | passed |
| test_set_value_creates_new_dict_key | passed |
| test_set_value_dash_appends_in_nested_list | passed |
| test_set_value_dash_in_dict_is_a_key | passed |
| test_set_value_escaped_key_is_decoded | passed |
| test_set_value_invalid_tilde_escape_raises_value_error | passed |
| test_set_value_list_dash_appends | passed |
| test_set_value_list_index_beyond_length_raises_index_error | passed |
| test_set_value_list_index_equal_length_raises_index_error | passed |
| test_set_value_list_index_replaces | passed |
| test_set_value_list_leading_zero_raises_index_error | passed |
| test_set_value_missing_dict_parent_raises_key_error | passed |
| test_set_value_out_of_range_parent_raises_index_error | passed |
| test_set_value_pointer_without_leading_slash_raises_value_error | passed |
| test_set_value_replaces_existing_dict_key | passed |
| test_set_value_returns_new_document_input_unchanged | passed |
| test_set_value_root_pointer_returns_value | passed |
| test_set_value_scalar_parent_raises_key_error | passed |
| test_set_value_stores_value_as_given | passed |
| test_tilde01_decodes_to_tilde_then_one | passed |
| test_tilde0_decodes_to_tilde | passed |
| test_tilde1_decodes_to_slash | passed |

Run them locally from this folder: `python -m unittest -v test_json_pointer.py`.
