# Bank: in-memory transfers

This package provides a small in-memory `Bank` class in `bank.py`.

## API

- `Bank()` creates an empty bank.
- `open_account(account_id, initial_balance)` opens an account. The initial balance must be a non-negative number. Opening an account that is already open raises `DuplicateAccountError`.
- `balance(account_id)` returns the balance. An unopened account raises `AccountNotFoundError`, which is a `KeyError`.
- `transfer(from_id, to_id, amount)` moves `amount` from the source to the target and returns `None`.

## Transfer rules

- A missing source or target account raises `AccountNotFoundError` (a `KeyError`) and changes nothing.
- An amount larger than the source balance raises `InsufficientFundsError` (a `ValueError`) immediately and changes nothing. The transfer does not wait for funds.
- A negative, NaN, boolean or non-numeric amount raises `InvalidAmountError`.
- Every error class also derives from `RuntimeError`.
- Balances are validated and snapshotted before any mutation. If an exception occurs while the debit and credit are applied, both original balances are restored and the exception is re-raised.
- Balances never become negative through `transfer`.

## Concurrency limitation

The implementation uses no locks and no threads. Validation and application run in a single synchronous method with no yield points, so a single caller always sees a consistent result. Parallel execution from several OS threads is not guarded by a lock and is not supported by this design.

## Storage

All data is held in memory and is lost when the `Bank` object is discarded.