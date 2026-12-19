# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_bracket.py`, the acceptance suite the task owner approved before any code was written (ts8661a09ad443).
- Run: docker sandbox, `python -m unittest -v test_bracket.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_champion_full_run_eight | passed |
| test_champion_none_until_final | passed |
| test_duplicate_names_rejected | passed |
| test_example_five_players_draw | passed |
| test_fewer_than_two_players_rejected | passed |
| test_lost_in_none_before_any_result | passed |
| test_lost_in_round_of_knockout | passed |
| test_lost_in_unknown_name | passed |
| test_matches_invalid_round | passed |
| test_names_are_case_sensitive | passed |
| test_report_advances_winner | passed |
| test_report_rejects_unpaired_or_decided | passed |
| test_report_winner_can_be_second_name | passed |
| test_rounds_for_player_counts | passed |
| test_seed_order_eight_players | passed |
| test_six_players_byes_not_listed | passed |
| test_three_players_bye_gives_round_two_opponent | passed |
| test_two_player_final_listed | passed |
| test_two_players_accepted | passed |
| test_undo_nothing_raises | passed |
| test_undo_reopens_match | passed |
| test_undo_repeatable_and_skips_byes | passed |

Run them locally from this folder: `python -m unittest -v test_bracket.py`.
