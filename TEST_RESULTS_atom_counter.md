# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_atom_counter.py`, the acceptance suite the task owner approved before any code was written (ts6cc145e5c608).
- Run: docker sandbox, `python -m unittest -v test_atom_counter.py`.
- Result: 19 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_deeply_nested_groups | passed |
| test_element_without_number_counts_one | passed |
| test_example_ca_oh2 | passed |
| test_explicit_count_one | passed |
| test_group_multiplier_applies_to_all_atoms | passed |
| test_group_multiplier_multi_digit | passed |
| test_group_multiplier_one | passed |
| test_group_with_element_merges_with_outside | passed |
| test_multi_digit_count | passed |
| test_multi_digit_count_in_formula | passed |
| test_multi_digit_count_large | passed |
| test_nested_group_with_one_multiplier | passed |
| test_nested_groups_multiply_through | passed |
| test_repeated_element_counts_are_combined | passed |
| test_returns_dict_of_symbol_to_count | passed |
| test_simple_formula_water | passed |
| test_single_element_without_number | passed |
| test_two_letter_symbol_is_one_element | passed |
| test_uppercase_only_starts_new_element | passed |

Run them locally from this folder: `python -m unittest -v test_atom_counter.py`.
