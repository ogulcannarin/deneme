# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_tictactoe.py`, the acceptance suite the task owner approved before any code was written (ts0956b46449bd).
- Run: docker sandbox, `python -m unittest -v test_tictactoe.py`.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.
- Program: start it with `python xox.py`; the tests started it the same way.

| Test | Result |
|---|---|
| test_board_is_shown_after_each_move | passed |
| test_column_win_shows_winner_o | passed |
| test_diagonal_win_shows_winner_x | passed |
| test_draw_message_when_board_is_full | passed |
| test_is_draw_false_for_partial_board | passed |
| test_is_draw_false_when_full_board_has_winner | passed |
| test_is_draw_true_for_full_board_without_line | passed |
| test_mark_stays_after_later_moves | passed |
| test_new_board_cells_are_empty | passed |
| test_place_accepts_edge_rows_and_columns | passed |
| test_place_column_four_raises_value_error | passed |
| test_place_column_zero_raises_value_error | passed |
| test_place_row_four_raises_value_error | passed |
| test_place_row_zero_raises_value_error | passed |
| test_place_sets_mark_in_chosen_cell | passed |
| test_program_shows_empty_board_before_first_move | passed |
| test_row_win_shows_winner_x | passed |
| test_winner_anti_diagonal_for_o | passed |
| test_winner_column_for_o | passed |
| test_winner_diagonal_for_x | passed |
| test_winner_none_on_empty_board | passed |
| test_winner_none_with_two_in_a_line | passed |
| test_winner_row_for_x | passed |
| test_x_moves_first_and_players_alternate | passed |

Run them locally from this folder: `python -m unittest -v test_tictactoe.py`.
