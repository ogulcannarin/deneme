# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_satis_oku.py`, the acceptance suite the task owner approved before any code was written (ts292e59027492).
- Run: docker sandbox, `python -m unittest -v test_satis_oku.py`.
- Result: 56 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_adet_negative_rejected | passed |
| test_adet_one_accepted | passed |
| test_adet_text_rejected | passed |
| test_adet_zero_rejected | passed |
| test_blank_and_whitespace_lines_skipped | passed |
| test_empty_bolge_rejected | passed |
| test_empty_urun_rejected | passed |
| test_error_message_contains_physical_line_number | passed |
| test_fields_are_stripped | passed |
| test_group_ay_keys_are_year_month | passed |
| test_group_ay_oldest_first_regardless_of_ciro | passed |
| test_group_bolge_case_variants_merge | passed |
| test_group_bolge_ties_alphabetical | passed |
| test_group_ciro_is_adet_times_kurus | passed |
| test_group_empty_list | passed |
| test_group_invalid_alan_rejected | passed |
| test_group_urun_totals | passed |
| test_grupla_and_suz_importable_from_satis_grup | passed |
| test_header_any_order_is_accepted | passed |
| test_header_extra_column_rejected | passed |
| test_header_missing_column_rejected | passed |
| test_header_names_trimmed | passed |
| test_header_wrong_name_rejected | passed |
| test_invalid_date_rejected | passed |
| test_leap_day_accepted | passed |
| test_nonexistent_date_rejected | passed |
| test_price_12_50_and_12 | passed |
| test_price_12_5_is_1250 | passed |
| test_price_malformed_rejected | passed |
| test_price_negative_rejected | passed |
| test_price_three_decimals_rejected | passed |
| test_price_two_decimals | passed |
| test_price_zero_is_accepted | passed |
| test_quoted_field_with_comma | passed |
| test_row_wrong_field_count_rejected | passed |
| test_rows_in_order_with_types | passed |
| test_suz_bas_after_son_rejected | passed |
| test_suz_bas_equals_son_accepted | passed |
| test_suz_bas_only | passed |
| test_suz_bolge_case_insensitive | passed |
| test_suz_bolge_casefold_sharp_s | passed |
| test_suz_bolge_filter | passed |
| test_suz_date_range_inclusive | passed |
| test_suz_keeps_original_order | passed |
| test_suz_no_criteria_returns_all | passed |
| test_suz_son_only | passed |
| test_tablo_all_lines_same_width | passed |
| test_tablo_ciro_two_decimals | passed |
| test_tablo_empty_groups | passed |
| test_tablo_exact_text | passed |
| test_tablo_first_column_left_aligned | passed |
| test_tablo_header_and_dash_lines | passed |
| test_tablo_no_trailing_spaces_or_newline | passed |
| test_tablo_numbers_right_aligned | passed |
| test_tablo_returns_str | passed |
| test_tablo_toplam_sums | passed |

Run them locally from this folder: `python -m unittest -v test_satis_oku.py`.
