# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_permission_book.py`, the acceptance suite the task owner approved before any code was written (ts7798f811290d).
- Run: docker sandbox, `python -m unittest -v test_permission_book.py`.
- Result: 43 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_parent_brings_inherited_rules | passed |
| test_add_parent_longer_cycle_raises_and_changes_nothing | passed |
| test_add_parent_self_cycle_raises_and_changes_nothing | passed |
| test_add_parent_unknown_role_raises_key_error | passed |
| test_add_role_duplicate_raises_value_error | passed |
| test_add_role_inherits_parent_rules | passed |
| test_add_role_unknown_parent_raises_key_error | passed |
| test_add_role_without_parents_creates_usable_role | passed |
| test_area_wildcard_matches_only_its_area | passed |
| test_assign_unknown_role_raises_key_error | passed |
| test_clear_rule_invalid_pattern_raises_value_error | passed |
| test_clear_rule_missing_pattern_returns_false | passed |
| test_clear_rule_returns_true_then_false | passed |
| test_clear_rule_unknown_role_raises_key_error | passed |
| test_direct_roles_combined_at_distance_zero | passed |
| test_exact_rule_matches_only_that_permission | passed |
| test_invalid_patterns_raise_value_error | passed |
| test_invalid_permission_names_raise_value_error | passed |
| test_multi_level_inheritance | passed |
| test_nearest_allow_beats_farther_deny | passed |
| test_nearest_deny_beats_farther_allow | passed |
| test_no_matching_rule_returns_false | passed |
| test_request_example_intern_staff | passed |
| test_rule_on_unrelated_role_is_ignored | passed |
| test_same_distance_deny_beats_allow | passed |
| test_set_rule_replaces_same_pattern | passed |
| test_set_rule_unknown_role_raises_key_error | passed |
| test_shortest_path_decides_distance | passed |
| test_specificity_does_not_matter | passed |
| test_star_rule_matches_everything | passed |
| test_unassign_removes_access | passed |
| test_unassign_returns_true_once_then_false | passed |
| test_unassign_unknown_role_raises_key_error | passed |
| test_unassign_unknown_user_returns_false | passed |
| test_unknown_role_key_error_in_every_method | passed |
| test_unknown_user_returns_false | passed |
| test_valid_patterns_accepted | passed |
| test_valid_permission_names_accepted | passed |
| test_who_can_empty_when_nobody_allowed | passed |
| test_who_can_excludes_unassigned_user | passed |
| test_who_can_invalid_permission_raises_value_error | passed |
| test_who_can_lists_allowed_users_alphabetically | passed |
| test_who_can_returns_list | passed |

Run them locally from this folder: `python -m unittest -v test_permission_book.py`.
