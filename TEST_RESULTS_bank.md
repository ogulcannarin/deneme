# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_bank.py`, the acceptance suite the task owner approved before any code was written (ts230592060ff5).
- Run: docker sandbox, `python -m unittest -v test_bank.py`.
- Result: 9 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| test_balance_returns_opened_amount | passed |
| test_balance_unknown_account_keyerror | passed |
| test_failure_after_debit_restores_source | passed |
| test_missing_account_keyerror_no_change | passed |
| test_opposite_direction_transfers_complete | passed |
| test_overdraw_rejected_valueerror_no_change | passed |
| test_repeated_transfers_never_negative | passed |
| test_transfer_moves_amount | passed |
| test_transfer_whole_balance_allowed | passed |

Run them locally from this folder: `python -m unittest -v test_bank.py`.
