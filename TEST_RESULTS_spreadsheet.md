# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_spreadsheet.py`, the acceptance suite the task owner approved before any code was written (ts756b0bb8ea4b).
- Run: docker sandbox, `python -m unittest -v test_spreadsheet.py`.
- Result: 27 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_average | passed |
| test_bad_formula_rejected | passed |
| test_chain_and_diamond | passed |
| test_cycle_keeps_previous_value_of_cell | passed |
| test_cycle_leaves_sheet_unchanged | passed |
| test_dependent_recalculated_after_change | passed |
| test_direct_cycle_rejected | passed |
| test_division | passed |
| test_formula_precedence | passed |
| test_formula_reads_cell | passed |
| test_formula_replaced_rewires_dependency | passed |
| test_integer_is_stored_and_returned | passed |
| test_invalid_cell_name_rejected | passed |
| test_long_cycle_rejected | passed |
| test_min_max | passed |
| test_number_is_stored_and_returned | passed |
| test_number_zero_is_stored | passed |
| test_overwrite_formula_with_number_stops_dependency | passed |
| test_range_dependent_recalculated | passed |
| test_self_reference_rejected | passed |
| test_shared_refs_are_not_a_cycle | passed |
| test_sum_2d_range | passed |
| test_sum_over_range | passed |
| test_text_change_breaks_dependent_raises | passed |
| test_text_in_arithmetic_raises | passed |
| test_text_is_stored_and_returned | passed |
| test_text_overwrites_number | passed |

Run them locally from this folder: `python -m unittest -v test_spreadsheet.py`.
