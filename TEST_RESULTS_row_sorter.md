# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_row_sorter.py`, the acceptance suite the task owner approved before any code was written (tsc67ca505db9a).
- Run: docker sandbox, `python -m unittest -v test_row_sorter.py`.
- Result: 15 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python sort_cli.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_all_data_rows_kept | passed |
| test_any_column_can_be_chosen | passed |
| test_column_chosen_by_name_not_position | passed |
| test_column_name_with_spaces | passed |
| test_header_row_stays_first | passed |
| test_input_file_unchanged | passed |
| test_multi_word_values_kept | passed |
| test_plain_text_comparison_puts_10_before_9 | passed |
| test_program_column_name_with_spaces | passed |
| test_program_input_file_unchanged | passed |
| test_program_shows_output_path | passed |
| test_program_sorts_by_chosen_column | passed |
| test_program_writes_sorted_file_with_args | passed |
| test_result_written_to_new_file | passed |
| test_rows_ordered_ascending_by_named_column | passed |

Run them locally from this folder: `python -m unittest -v test_row_sorter.py`.
