# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_gradebook.py`, the acceptance suite the task owner approved before any code was written (tsd963390df335).
- Run: docker sandbox, `python -m unittest -v test_gradebook.py`.
- Result: 18 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_grade_and_average_rounding | passed |
| test_average_two_decimal_rounding | passed |
| test_average_unknown_student_keyerror | passed |
| test_empty_student_name_rejected | passed |
| test_error_leaves_records_unchanged | passed |
| test_letter_grade_does_not_change_state | passed |
| test_letter_grade_fractional_average_uses_lower_bound | passed |
| test_letter_grade_thresholds | passed |
| test_letter_grade_unknown_student_keyerror | passed |
| test_letter_grade_uses_rounded_average | passed |
| test_non_integer_score_rejected | passed |
| test_score_above_range_rejected | passed |
| test_score_below_range_rejected | passed |
| test_score_lower_bound_accepted | passed |
| test_score_upper_bound_accepted | passed |
| test_top_n_boundary_and_below | passed |
| test_top_n_larger_than_count_returns_all | passed |
| test_top_orders_by_average_then_name | passed |

Run them locally from this folder: `python -m unittest -v test_gradebook.py`.
