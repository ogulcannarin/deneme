# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_hospital_scheduler.py`, the acceptance suite the task owner approved before any code was written (ts0354f6573309).
- Run: docker sandbox, `python -m unittest -v test_hospital_scheduler.py`.
- Result: 22 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_after_availability_end | passed |
| test_at_availability_bounds_accepted | passed |
| test_back_to_back_accepted | passed |
| test_before_availability | passed |
| test_book_record | passed |
| test_branch_mismatch | passed |
| test_cancel_moves_waiting_patient | passed |
| test_cancel_none_when_nobody_waits | passed |
| test_cancelled_appointment_not_listed | passed |
| test_cancelled_slot_bookable_again | passed |
| test_different_doctor_same_time_accepted | passed |
| test_equal_urgency_arrival_order | passed |
| test_join_entry_fields | passed |
| test_moved_patient_not_placed_twice | passed |
| test_other_doctor_waiter_not_moved | passed |
| test_other_time_waiter_not_moved | passed |
| test_refused_booking_creates_nothing | passed |
| test_same_doctor_contained_overlap_refused | passed |
| test_same_doctor_partial_overlap_refused | passed |
| test_same_patient_overlap_other_doctor_refused | passed |
| test_unknown_doctor | passed |
| test_urgency_highest_first | passed |

Run them locally from this folder: `python -m unittest -v test_hospital_scheduler.py`.
