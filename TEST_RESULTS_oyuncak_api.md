# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_oyuncak_api.py`, the acceptance suite the task owner approved before any code was written (ts17b41f18ff66).
- Run: docker sandbox, `python -m unittest -v test_oyuncak_api.py`.
- Result: 14 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_fourth_loan_is_409 | passed |
| test_join_queue_for_lent_toy_accepted | passed |
| test_lent_toy_unavailable_to_others | passed |
| test_loan_of_lent_toy_is_409 | passed |
| test_member_may_hold_three_toys | passed |
| test_post_toys_registers_toy | passed |
| test_queue_is_first_in_first_out | passed |
| test_queue_join_for_lent_toy_accepted | passed |
| test_reserved_member_at_limit_keeps_reservation | passed |
| test_reserved_toy_not_lent_automatically | passed |
| test_return_frees_member_limit | passed |
| test_return_reserves_for_front_of_queue | passed |
| test_returned_toy_available_again | passed |
| test_returned_toy_reserved_for_queued_member_over_http | passed |

Run them locally from this folder: `python -m unittest -v test_oyuncak_api.py`.
