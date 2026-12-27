# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_sinif_oylama_api.py`, the acceptance suite the task owner approved before any code was written (tsb6ae23630d87).
- Run: docker sandbox, `python -m unittest -v test_sinif_oylama_api.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_changed_vote_keeps_single_vote | passed |
| test_close_poll_returns_closed | passed |
| test_closed_poll_results_count_each_option | passed |
| test_closed_results_contain_poll_id | passed |
| test_create_poll_accepts_three_options | passed |
| test_create_poll_returns_201_open_with_options | passed |
| test_create_poll_with_empty_options_refused | passed |
| test_create_poll_with_one_option_refused | passed |
| test_create_poll_without_options_refused | passed |
| test_each_student_vote_is_counted | passed |
| test_new_vote_on_closed_poll_refused | passed |
| test_open_poll_results_hide_counts | passed |
| test_options_without_votes_show_zero | passed |
| test_refused_option_does_not_change_earlier_vote | passed |
| test_rejected_vote_on_closed_poll_leaves_counts | passed |
| test_results_of_open_poll_refused_with_409 | passed |
| test_same_student_changes_vote | passed |
| test_vote_change_on_closed_poll_refused | passed |
| test_vote_for_unknown_option_refused | passed |
| test_vote_on_open_poll_is_accepted | passed |
| test_vote_without_option_refused | passed |
| test_vote_without_student_refused | passed |

Run them locally from this folder: `python -m unittest -v test_sinif_oylama_api.py`.
