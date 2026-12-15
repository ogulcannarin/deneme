# Acceptance test results

Written by the delivery server from the recorded test run, not by the coding agent.

- Tests: `test_feature.test.ts`, the acceptance suite the task owner approved before any code was written (ts9b5f1046a4f5).
- Run: the pinned TypeScript sandbox image; the result is bound to a signed receipt.
- Result: 17 passed, 0 failed.
- Reviewer verdict: approved.

| Test | Result |
|---|---|
| Account > balance is read-only from outside: assigning it throws TypeError and the value is unchanged | passed |
| Account > deposit accepts 1 kuruş as the smallest positive integer amount | passed |
| Account > deposit adds the amount to the balance | passed |
| Account > deposit throws RangeError for amounts 0, -1, 1.5, NaN or Infinity and leaves the balance unchanged | passed |
| Account > withdraw accepts exactly the whole balance and leaves 0 | passed |
| Account > withdraw subtracts the amount from the balance | passed |
| Account > withdraw throws RangeError for amounts 0, -1, 1.5, NaN or Infinity and leaves the balance unchanged | passed |
| Account > withdraw throws RangeError when the amount exceeds the balance and leaves the balance unchanged | passed |
| Bank > get throws RangeError when no account has that id | passed |
| Bank > open returns a new Account, and get with the same id returns that same instance | passed |
| Bank > open throws RangeError when an account with the same id exists, and keeps the existing account | passed |
| Bank > transfer accepts exactly the whole source balance and leaves the source at 0 | passed |
| Bank > transfer moves the amount: the source decreases and the destination increases by that amount | passed |
| Bank > transfer throws RangeError for amounts 0, -1, 1.5, NaN or Infinity and leaves both balances unchanged | passed |
| Bank > transfer throws RangeError when from and to are the same account and leaves the balance unchanged | passed |
| Bank > transfer throws RangeError when the destination does not exist and leaves both balances unchanged | passed |
| Bank > transfer throws RangeError when the source balance is insufficient and leaves both balances unchanged | passed |
