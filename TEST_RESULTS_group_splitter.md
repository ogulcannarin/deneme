# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_group_splitter.py`, the acceptance suite the task owner approved before any code was written (tse3fe16e2eed2).
- Run: docker sandbox, `python -m unittest -v test_group_splitter.py`.
- Result: 16 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python group_students.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_even_split_of_large_class | passed |
| test_every_name_in_exactly_one_group | passed |
| test_more_groups_than_names_gives_empty_groups | passed |
| test_multiword_name_kept_whole | passed |
| test_negative_groups_raises_value_error | passed |
| test_one_group_holds_all_names | passed |
| test_program_asks_again_for_non_number | passed |
| test_program_asks_again_for_zero_groups | passed |
| test_program_keeps_multiword_names | passed |
| test_program_negative_groups_asks_again | passed |
| test_program_one_group_lists_all | passed |
| test_program_shows_each_group_with_heading | passed |
| test_program_shows_empty_groups_when_more_groups_than_students | passed |
| test_repeated_splits_differ | passed |
| test_sizes_differ_by_at_most_one | passed |
| test_zero_groups_raises_value_error | passed |

Run them locally from this folder: `python -m unittest -v test_group_splitter.py`.
