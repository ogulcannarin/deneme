# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_qr_image.py`, the acceptance suite the task owner approved before any code was written (tscc3fd7c196c0).
- Run: docker sandbox, `python -m unittest -v test_qr_image.py`.
- Result: 39 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_any_square_matrix_is_drawn | passed |
| test_border_below_0_raises_valueerror | passed |
| test_bytearray_and_memoryview_decode_as_before | passed |
| test_default_scale_4_and_border_4 | passed |
| test_directory_path_raises_valueerror | passed |
| test_empty_matrix_raises_valueerror | passed |
| test_every_version_1_to_40_is_decoded | passed |
| test_file_and_memory_inputs_give_same_matrix | passed |
| test_file_with_non_png_raises_valueerror | passed |
| test_file_without_symbol_raises_valueerror | passed |
| test_fully_transparent_pixel_is_light | passed |
| test_gray_alpha_bit_depths_8_and_16 | passed |
| test_gray_threshold_is_half_of_maximum | passed |
| test_grayscale_all_bit_depths | passed |
| test_image_size_is_matrix_plus_border_times_scale | passed |
| test_image_without_symbol_raises_valueerror | passed |
| test_input_matrix_is_not_modified | passed |
| test_matrix_to_png_returns_png_file_bytes | passed |
| test_missing_path_raises_valueerror | passed |
| test_module_size_is_read_from_image | passed |
| test_non_png_input_raises_valueerror | passed |
| test_non_square_matrix_raises_valueerror | passed |
| test_other_input_types_raise_valueerror | passed |
| test_palette_bit_depths_1_2_4_8 | passed |
| test_path_pathlike_decodes_file_content | passed |
| test_path_str_decodes_file_content | passed |
| test_quiet_zone_is_excluded | passed |
| test_rgb_bit_depths_8_and_16 | passed |
| test_rgb_pure_red_dark_and_yellow_light | passed |
| test_rgba_bit_depths_8_and_16 | passed |
| test_round_trip_with_other_scale_and_border | passed |
| test_rows_are_top_to_bottom_and_zero_one_lists | passed |
| test_scale_1_and_border_0_are_accepted | passed |
| test_scale_below_1_raises_valueerror | passed |
| test_str_that_is_not_a_path_raises_valueerror | passed |
| test_symbol_without_finder_pattern_raises_valueerror | passed |
| test_valid_qr_round_trip_default_settings | passed |
| test_value_other_than_0_1_raises_valueerror | passed |
| test_versions_outside_1_to_40_raise_valueerror | passed |

Run them locally from this folder: `python -m unittest -v test_qr_image.py`.
