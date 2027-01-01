# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_chess_board.py`, the acceptance suite the task owner approved before any code was written (tsfc7bb6a3a0d0).
- Run: docker sandbox, `python -m unittest -v test_chess_board.py`.
- Result: 75 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_active_status_and_result | passed |
| test_apply_illegal_move_raises | passed |
| test_apply_move_keeps_old_position | passed |
| test_can_claim_draw_fifty_moves | passed |
| test_can_claim_draw_threefold | passed |
| test_castling_listed_and_applied | passed |
| test_castling_not_through_attacked_square | passed |
| test_castling_rights_after_king_move | passed |
| test_castling_rights_after_rook_captured | passed |
| test_castling_rights_after_rook_move | passed |
| test_checkmate_black_mates_result_0_1 | passed |
| test_checkmate_white_mates_result_1_0 | passed |
| test_count_depth_zero_is_one | passed |
| test_count_position3_depth_one_is_14 | passed |
| test_count_position3_depth_two_is_191 | passed |
| test_count_start_depth_three_is_8902 | passed |
| test_count_start_depth_two_is_400 | passed |
| test_default_start | passed |
| test_en_passant_after_double_push_and_cleared | passed |
| test_en_passant_capture_listed_and_applied | passed |
| test_fen_castling_needs_king_and_rook | passed |
| test_fen_exactly_one_king_per_side | passed |
| test_fen_malformed_fields_raise | passed |
| test_fen_needs_six_fields | passed |
| test_fen_no_pawn_on_first_or_last_rank | passed |
| test_fen_round_trip | passed |
| test_fen_row_must_cover_eight_squares | passed |
| test_fen_side_not_to_move_in_check | passed |
| test_fivefold_repetition_at_fifth_occurrence | passed |
| test_from_san_ambiguous_raises | passed |
| test_from_san_ignores_trailing_marks | passed |
| test_from_san_no_match_raises | passed |
| test_from_san_promotion | passed |
| test_from_san_short_and_long_forms | passed |
| test_from_san_zero_castling | passed |
| test_game_accepts_start_fen | passed |
| test_halfmove_and_fullmove_quiet_moves | passed |
| test_halfmove_reset_by_capture | passed |
| test_halfmove_reset_by_pawn_move | passed |
| test_history_in_order | passed |
| test_insufficient_minor_piece_alone | passed |
| test_insufficient_same_colour_bishops | passed |
| test_is_check_values | passed |
| test_no_castling_out_of_check | passed |
| test_no_seventyfive_before_150 | passed |
| test_opposite_colour_bishops_not_insufficient | passed |
| test_piece_at_invalid_square_raises | passed |
| test_piece_at_letters_and_empty | passed |
| test_play_after_game_over_raises | passed |
| test_play_illegal_leaves_game | passed |
| test_play_returns_short_notation | passed |
| test_position_snapshot_unchanged_by_play | passed |
| test_promotions_listed | passed |
| test_san_round_trip_all_legal_moves | passed |
| test_seventyfive_moves_at_150 | passed |
| test_stalemate_result_draw | passed |
| test_start_constant_text | passed |
| test_start_has_20_sorted_moves | passed |
| test_start_position_fields | passed |
| test_status_priority_insufficient_first | passed |
| test_to_pgn_black_ending_result | passed |
| test_to_pgn_fen_tag_and_black_start | passed |
| test_to_pgn_no_fen_tag_for_standard_start | passed |
| test_to_pgn_tags_and_movetext | passed |
| test_to_san_castling | passed |
| test_to_san_check_suffix | passed |
| test_to_san_checkmate_suffix | passed |
| test_to_san_file_disambiguation | passed |
| test_to_san_full_disambiguation | passed |
| test_to_san_ignores_pinned_piece | passed |
| test_to_san_piece_pawn_and_capture | passed |
| test_to_san_promotion | passed |
| test_to_san_rank_disambiguation | passed |
| test_undo_takes_back_move | passed |
| test_undo_without_moves_raises | passed |

Run them locally from this folder: `python -m unittest -v test_chess_board.py`.
