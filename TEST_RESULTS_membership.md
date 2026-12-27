# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_membership.py`, the acceptance suite the task owner approved before any code was written (ts6749a899e8cd).
- Run: docker sandbox, `python -m unittest -v test_membership.py`.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_block_applies_to_other_classes | passed |
| test_block_ends_exactly_7_days_after_no_show | passed |
| test_block_is_per_member | passed |
| test_bookings_never_exceed_capacity_and_waitlist_keeps_arrival_order | passed |
| test_bookings_up_to_capacity_are_booked | passed |
| test_cancel_promotes_first_waiting_member | passed |
| test_cancel_without_waitlist_frees_seat | passed |
| test_counts_attended_classes_per_member | passed |
| test_early_unfreeze_extends_by_days_actually_frozen | passed |
| test_end_date_is_start_plus_duration | passed |
| test_freeze_extends_end_by_frozen_days | passed |
| test_full_class_waitlists_extra_member | passed |
| test_ignores_other_months_and_years | passed |
| test_missed_classes_are_not_counted | passed |
| test_month_boundaries_are_included | passed |
| test_no_show_with_notice_does_not_block | passed |
| test_no_show_without_notice_blocks_booking_on_6th_day | passed |
| test_sessions_on_different_dates_have_separate_capacity | passed |
| test_status_active_before_end_date | passed |
| test_status_active_on_freeze_end_date | passed |
| test_status_after_early_unfreeze | passed |
| test_status_expired_from_end_date | passed |
| test_status_frozen_inside_freeze_period | passed |
| test_zero_day_freeze_keeps_end_date | passed |

Run them locally from this folder: `python -m unittest -v test_membership.py`.
