# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_asm_reader.py`, the acceptance suite the task owner approved before any code was written (tsb14e7641d4db).
- Run: docker sandbox, `python -m unittest -v test_asm_reader.py`.
- Result: 50 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_mul | passed |
| test_asm_error_is_exception_subclass | passed |
| test_call_argument_is_target_index | passed |
| test_call_ret_nested_lifo | passed |
| test_comments_and_blank_lines_skipped | passed |
| test_default_max_steps_10000 | passed |
| test_div_by_zero_reports_div_index | passed |
| test_div_truncates_toward_zero | passed |
| test_div_uses_second_as_left | passed |
| test_dup_copies_top | passed |
| test_duplicate_label_reports_second_line | passed |
| test_end_of_program_ends_normally | passed |
| test_extra_argument_line | passed |
| test_halt_ends_program | passed |
| test_jmp_skips_instructions | passed |
| test_jump_to_end_label_ends_normally | passed |
| test_jz_argument_is_target_index | passed |
| test_jz_jumps_on_zero_and_pops | passed |
| test_jz_no_jump_on_nonzero | passed |
| test_label_at_end_is_len_program | passed |
| test_label_marks_next_instruction | passed |
| test_label_names_case_sensitive | passed |
| test_load_store_return_name | passed |
| test_load_unstored_is_error | passed |
| test_machine_error_is_exception_subclass | passed |
| test_malformed_integer_line | passed |
| test_malformed_name_line | passed |
| test_max_steps_end_without_halt | passed |
| test_max_steps_exact_limit_ok | passed |
| test_max_steps_halt_counts | passed |
| test_max_steps_loop_fails_at_next_index | passed |
| test_max_steps_zero_fails_first | passed |
| test_missing_argument_line | passed |
| test_name_pattern_accepts_underscore_and_digits | passed |
| test_negative_push_print | passed |
| test_opcodes_case_insensitive_upper_result | passed |
| test_pop_discards_top | passed |
| test_push_accepts_negative_integer | passed |
| test_push_print | passed |
| test_ret_without_call_error | passed |
| test_run_accepts_program_list | passed |
| test_stack_underflow_reports_index | passed |
| test_store_overwrites | passed |
| test_store_then_load | passed |
| test_sub_uses_second_as_left | passed |
| test_swap_exchanges_top_two | passed |
| test_undefined_label_reports_jump_line | passed |
| test_unknown_opcode_line | passed |
| test_variable_names_case_sensitive | passed |
| test_zero_argument_ops_return_none | passed |

Run them locally from this folder: `python -m unittest -v test_asm_reader.py`.
