# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_notification_engine.py`, the acceptance suite the task owner approved before any code was written (ts92c9bd8bada1).
- Run: docker sandbox, `python -m unittest -v test_notification_engine.py`.
- Result: 24 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_acknowledged_never_handed_out_again | passed |
| test_at_most_one_per_phone | passed |
| test_due_hands_out_message_of_online_phone | passed |
| test_each_notification_has_own_expiry | passed |
| test_expired_earlier_releases_later | passed |
| test_expired_not_handed_out | passed |
| test_expired_status_visible_without_due | passed |
| test_expired_while_phone_closed_never_handed_out | passed |
| test_expiry_boundary_still_deliverable_at_expiry_time | passed |
| test_going_offline_stops_delivery | passed |
| test_held_notification_delivered_when_phone_comes_online | passed |
| test_later_not_handed_until_earlier_acknowledged | passed |
| test_no_expiry_never_expires | passed |
| test_offline_phone_not_handed_out | passed |
| test_only_online_phones_listed | passed |
| test_phones_are_independent | passed |
| test_report_failure_returns_to_queued | passed |
| test_retry_without_limit | passed |
| test_same_phone_handed_out_in_submission_order | passed |
| test_status_delivered_after_acknowledge | passed |
| test_status_names_are_the_four_words | passed |
| test_status_sent_after_due | passed |
| test_submit_returns_int_id_with_queued_status | passed |
| test_unacknowledged_sent_is_handed_out_again | passed |

Run them locally from this folder: `python -m unittest -v test_notification_engine.py`.
