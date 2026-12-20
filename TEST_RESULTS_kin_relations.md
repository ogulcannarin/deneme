# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_kin_relations.py`, the acceptance suite the task owner approved before any code was written (tsd9f9186f9815).
- Run: docker sandbox, `python -m unittest -v test_kin_relations.py`.
- Result: 51 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_duplicate_raises | passed |
| test_add_empty_name_raises | passed |
| test_add_then_query_works | passed |
| test_add_whitespace_name_accepted | passed |
| test_ancestors_excludes_self | passed |
| test_ancestors_unknown_raises | passed |
| test_aunt_degree | passed |
| test_aunt_uncle_relation | passed |
| test_cousin_relation | passed |
| test_cousins_not_siblings | passed |
| test_deep_ladder_queries | passed |
| test_degree_unknown_raises | passed |
| test_direct_cycle_raises | passed |
| test_duplicate_link_raises | passed |
| test_example_cousins_degree | passed |
| test_failed_cycle_changes_nothing | passed |
| test_failed_duplicate_changes_nothing | passed |
| test_failed_third_parent_changes_nothing | passed |
| test_full_siblings | passed |
| test_grand_niece_relation | passed |
| test_grandparent_distance_two | passed |
| test_great_aunt_relation | passed |
| test_half_siblings | passed |
| test_indirect_cycle_raises | passed |
| test_kin_error_is_value_error | passed |
| test_link_records_parent | passed |
| test_link_unknown_child_raises | passed |
| test_link_unknown_parent_raises | passed |
| test_names_are_case_sensitive | passed |
| test_nearest_common_ancestor_chosen | passed |
| test_niece_nephew_relation | passed |
| test_no_parents_gives_empty | passed |
| test_parent_and_child_degree | passed |
| test_parent_is_distance_one | passed |
| test_relation_ancestor | passed |
| test_relation_descendant | passed |
| test_relation_same | passed |
| test_relation_sibling | passed |
| test_relation_unknown_raises | passed |
| test_relation_unrelated | passed |
| test_same_person_degree | passed |
| test_self_link_raises | passed |
| test_shortest_distance_used | passed |
| test_sibling_degree | passed |
| test_siblings_excludes_self | passed |
| test_siblings_sorted | passed |
| test_siblings_unknown_raises | passed |
| test_third_parent_raises | passed |
| test_tie_prefers_smaller_first_count | passed |
| test_two_parents_allowed | passed |
| test_unrelated_degree_none | passed |

Run them locally from this folder: `python -m unittest -v test_kin_relations.py`.
