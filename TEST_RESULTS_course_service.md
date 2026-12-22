# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_course_record.py`, the acceptance suite the task owner approved before any code was written (tsa5b73c453c4b).
- Run: docker sandbox, `python -m unittest -v test_course_record.py`.
- Result: 89 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_add_duplicate_code_rejected | passed |
| test_add_then_get_returns_course | passed |
| test_code_accepts_digit_boundaries | passed |
| test_code_rejects_wrong_format | passed |
| test_codes_are_sorted | passed |
| test_course_fields_are_attributes | passed |
| test_courses_with_equal_fields_are_equal | passed |
| test_drop_frees_slot_for_fourth_course | passed |
| test_drop_missing_course_keyerror | passed |
| test_drop_not_enrolled_rejected | passed |
| test_drop_places_first_waiting_student | passed |
| test_drop_removes_student | passed |
| test_drop_returns_none_with_waitlist | passed |
| test_enroll_adds_student | passed |
| test_enroll_empty_student_rejected | passed |
| test_enroll_fills_exact_capacity | passed |
| test_enroll_full_course_rejected | passed |
| test_enroll_ignores_waitlist | passed |
| test_enroll_missing_course_keyerror | passed |
| test_enroll_rejects_fourth_course | passed |
| test_enroll_third_course_accepted | passed |
| test_enroll_twice_rejected | passed |
| test_free_seats_counts_unused | passed |
| test_free_seats_missing_keyerror | passed |
| test_free_seats_new_course_equals_seats | passed |
| test_free_seats_zero_when_full | passed |
| test_get_missing_code_raises_keyerror | passed |
| test_join_waitlist_allowed_with_two_courses | passed |
| test_join_waitlist_does_not_enroll | passed |
| test_join_waitlist_empty_name_valueerror | passed |
| test_join_waitlist_enrolled_student_valueerror | passed |
| test_join_waitlist_free_seat_valueerror | passed |
| test_join_waitlist_one_free_seat_valueerror | passed |
| test_join_waitlist_refused_at_three_courses | passed |
| test_join_waitlist_returns_position_from_one | passed |
| test_join_waitlist_twice_valueerror | passed |
| test_join_waitlist_unknown_course_keyerror | passed |
| test_leave_waitlist_not_on_list_valueerror | passed |
| test_leave_waitlist_removes_student | passed |
| test_leave_waitlist_unknown_course_keyerror | passed |
| test_negative_seats_rejected | passed |
| test_one_char_title_accepted | passed |
| test_open_course_duplicate_rejected | passed |
| test_open_course_invalid_stores_nothing | passed |
| test_open_course_returns_and_stores | passed |
| test_placement_no_eligible_leaves_seat_empty | passed |
| test_placement_places_at_most_one_student | passed |
| test_placement_skips_student_with_three_courses_keeps_position | passed |
| test_repo_does_not_enforce_seats | passed |
| test_restore_empty_snapshot | passed |
| test_restore_loses_waitlist | passed |
| test_restore_rejects_invalid_course | passed |
| test_restore_rejects_non_json | passed |
| test_restore_rejects_repeated_code | passed |
| test_restore_rejects_wrong_structure | passed |
| test_restore_round_trip | passed |
| test_schedule_empty_without_courses | passed |
| test_schedule_sorted | passed |
| test_seats_one_is_accepted | passed |
| test_seats_zero_rejected | passed |
| test_service_exposes_repo | passed |
| test_set_students_missing_course_keyerror | passed |
| test_set_students_replaces_list | passed |
| test_snapshot_exact_text | passed |
| test_snapshot_excludes_waitlist | passed |
| test_snapshot_of_empty_repo | passed |
| test_snapshot_orders_courses_and_students | passed |
| test_stale_enrolled_waitlist_entry_skipped_and_removed | passed |
| test_students_are_returned_sorted | passed |
| test_students_missing_course_keyerror | passed |
| test_students_start_empty | passed |
| test_title_must_not_be_empty | passed |
| test_transfer_already_in_target_valueerror | passed |
| test_transfer_fills_last_seat | passed |
| test_transfer_full_target_valueerror | passed |
| test_transfer_ignores_course_limit | passed |
| test_transfer_into_code_does_not_place | passed |
| test_transfer_leaves_other_courses_unchanged | passed |
| test_transfer_missing_from_code_keyerror | passed |
| test_transfer_missing_to_code_keyerror | passed |
| test_transfer_moves_student | passed |
| test_transfer_places_first_waiting_in_from_code | passed |
| test_transfer_returns_none | passed |
| test_transfer_same_code_valueerror | passed |
| test_transfer_student_not_enrolled_valueerror | passed |
| test_transfer_unknown_code_checked_first | passed |
| test_waitlist_empty_for_new_course | passed |
| test_waitlist_in_join_order | passed |
| test_waitlist_unknown_course_keyerror | passed |

Run them locally from this folder: `python -m unittest -v test_course_record.py`.
