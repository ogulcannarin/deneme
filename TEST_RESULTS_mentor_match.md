# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_mentor_match.py`, the acceptance suite the task owner approved before any code was written (tsa6eaec2a3a46).
- Run: docker sandbox, `python -m unittest -v test_mentor_match.py`.
- Result: 32 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_blocking_duplicate_name_raises | passed |
| test_blocking_negative_capacity_raises | passed |
| test_blocking_pairs_does_not_modify_inputs | passed |
| test_blocking_pairs_sorted_alphabetically | passed |
| test_blocking_undefined_name_raises | passed |
| test_capacity_equal_to_applicants | passed |
| test_capacity_limit_respected | passed |
| test_capacity_zero_takes_nobody | passed |
| test_displacement_frees_student | passed |
| test_duplicate_name_in_mentor_list_raises | passed |
| test_duplicate_name_in_student_list_raises | passed |
| test_empty_input_gives_empty_result | passed |
| test_example_from_request | passed |
| test_full_mentor_keeps_preferred_student_not_blocking | passed |
| test_full_mentor_partial_capacity_blocks | passed |
| test_full_mentor_prefers_new_student_blocks | passed |
| test_impossible_pair_not_blocking | passed |
| test_match_does_not_modify_inputs | passed |
| test_match_result_has_no_blocking_pairs_on_second_example | passed |
| test_mentor_keeps_preferred_student | passed |
| test_negative_capacity_raises | passed |
| test_one_sided_listing_not_paired | passed |
| test_result_has_every_student | passed |
| test_result_is_stable | passed |
| test_stable_assignment_gives_empty_list | passed |
| test_student_optimal_between_stable_matchings | passed |
| test_student_order_decides_choice | passed |
| test_student_prefers_current_not_blocking | passed |
| test_unassigned_student_with_empty_seat_blocks | passed |
| test_undefined_mentor_in_student_list_raises | passed |
| test_undefined_student_in_mentor_list_raises | passed |
| test_zero_capacity_never_blocks | passed |

Run them locally from this folder: `python -m unittest -v test_mentor_match.py`.
