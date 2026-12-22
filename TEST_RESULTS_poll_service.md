# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_poll_service.py`, the acceptance suite the task owner approved before any code was written (ts1920b6381509).
- Run: docker sandbox, `python -m unittest -v test_poll_service.py`.
- Result: 107 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_option_appends_and_returns_list | passed |
| test_add_option_bad_body_400 | passed |
| test_add_option_case_different_accepted | passed |
| test_add_option_closed_409 | passed |
| test_add_option_closed_raises_and_keeps_options | passed |
| test_add_option_duplicate_closed_400 | passed |
| test_add_option_duplicate_raises | passed |
| test_add_option_empty_raises | passed |
| test_add_option_error_body_form | passed |
| test_add_option_non_string_raises | passed |
| test_add_option_returns_201_options | passed |
| test_add_option_space_accepted_201 | passed |
| test_add_option_unknown_poll_404 | passed |
| test_add_option_unknown_poll_before_bad_body | passed |
| test_add_option_unknown_poll_keyerror | passed |
| test_add_option_whitespace_accepted | passed |
| test_added_option_can_be_voted | passed |
| test_added_option_votable_via_api | passed |
| test_added_option_zero_in_results | passed |
| test_case_different_options_accepted | passed |
| test_close_makes_closed | passed |
| test_close_missing_404 | passed |
| test_close_no_votes_winner_none | passed |
| test_close_returns_winner | passed |
| test_close_twice_200 | passed |
| test_close_twice_no_error | passed |
| test_close_unknown_poll_keyerror | passed |
| test_create_duplicate_option_400 | passed |
| test_create_empty_option_400 | passed |
| test_create_empty_question_400 | passed |
| test_create_missing_options_400 | passed |
| test_create_missing_question_400 | passed |
| test_create_non_dict_body_400 | passed |
| test_create_one_option_400 | passed |
| test_create_options_string_400 | passed |
| test_create_returns_201_id | passed |
| test_create_second_id_2 | passed |
| test_create_whitespace_question_201 | passed |
| test_create_wrong_question_type_400 | passed |
| test_duplicate_options_raise | passed |
| test_empty_option_raises | passed |
| test_empty_question_raises | passed |
| test_error_body_form | passed |
| test_first_id_is_1 | passed |
| test_get_missing_404 | passed |
| test_get_open_false_after_close | passed |
| test_get_returns_fields | passed |
| test_get_votes_path_404 | passed |
| test_ids_increment_by_one | passed |
| test_is_open_false_after_close | passed |
| test_is_open_true_for_new_poll | passed |
| test_is_open_unknown_poll_keyerror | passed |
| test_new_routes_non_numeric_id_404 | passed |
| test_new_routes_wrong_method_404 | passed |
| test_no_option_raises | passed |
| test_non_numeric_id_404 | passed |
| test_one_option_raises | passed |
| test_options_insertion_order | passed |
| test_options_returns_copy | passed |
| test_percentages_includes_new_option | passed |
| test_percentages_returns_200 | passed |
| test_percentages_rounding | passed |
| test_percentages_rounding_one_sixth | passed |
| test_percentages_unknown_poll_404 | passed |
| test_percentages_unknown_poll_keyerror | passed |
| test_percentages_zero_votes_api | passed |
| test_percentages_zero_without_votes | passed |
| test_repeat_closed_poll_keeps_vote | passed |
| test_repeat_unknown_option_keeps_vote | passed |
| test_repeat_vote_counted_once | passed |
| test_results_counts_votes | passed |
| test_results_unknown_poll_keyerror | passed |
| test_results_zero_for_no_votes | passed |
| test_same_voter_other_poll_allowed | passed |
| test_same_voter_same_option_unchanged | passed |
| test_same_voter_twice_replaces | passed |
| test_two_options_accepted | passed |
| test_unknown_path_404 | passed |
| test_vote_body_none_409 | passed |
| test_vote_change_closed_409 | passed |
| test_vote_change_invalid_option_409_keeps_vote | passed |
| test_vote_change_returns_200_results | passed |
| test_vote_closed_409 | passed |
| test_vote_closed_poll_raises | passed |
| test_vote_counts_one_vote | passed |
| test_vote_empty_voter_409 | passed |
| test_vote_empty_voter_raises | passed |
| test_vote_invalid_option_409 | passed |
| test_vote_missing_option_field_409 | passed |
| test_vote_missing_poll_404 | passed |
| test_vote_missing_poll_before_invalid_option | passed |
| test_vote_missing_voter_field_409 | passed |
| test_vote_returns_201_results | passed |
| test_vote_second_voter_201 | passed |
| test_vote_unknown_option_raises | passed |
| test_vote_unknown_poll_keyerror | passed |
| test_vote_whitespace_voter_201 | passed |
| test_vote_wrong_type_409 | passed |
| test_votes_accumulate | passed |
| test_whitespace_option_accepted | passed |
| test_whitespace_question_accepted | passed |
| test_whitespace_voter_accepted | passed |
| test_winner_most_votes | passed |
| test_winner_none_without_votes | passed |
| test_winner_tie_none | passed |
| test_winner_unknown_poll_keyerror | passed |
| test_wrong_method_404 | passed |

Run them locally from this folder: `python -m unittest -v test_poll_service.py`.
