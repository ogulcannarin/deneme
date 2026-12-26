'''In-memory bank with validated, rollback-safe transfers.'''

from typing import Any, Dict, Hashable, Union

Number = Union[int, float]


class AccountNotFoundError(KeyError, RuntimeError):
    '''Raised when an account id has not been opened.'''


class DuplicateAccountError(ValueError, RuntimeError):
    '''Raised when an account id is opened a second time.'''


class InsufficientFundsError(ValueError, RuntimeError):
    '''Raised when the source balance is smaller than the transfer amount.'''


class InvalidAmountError(ValueError, TypeError, RuntimeError):
    '''Raised when an amount is negative, NaN, boolean or non-numeric.'''


def _validate_amount(amount: Any) -> None:
    if isinstance(amount, bool) or not isinstance(amount, (int, float)):
        raise InvalidAmountError('amount must be an int or float, got ' + type(amount).__name__)
    if amount != amount:
        raise InvalidAmountError('amount must not be NaN')
    if amount < 0:
        raise InvalidAmountError('amount must not be negative, got ' + repr(amount))


class Bank:
    '''Holds account balances in memory and performs atomic transfers.'''

    def __init__(self) -> None:
        self._balances: Dict[Hashable, Number] = {}

    def open_account(self, account_id: Hashable, initial_balance: Number) -> None:
        '''Open a new account with the given non-negative initial balance.'''
        if account_id in self._balances:
            raise DuplicateAccountError('account already open: ' + repr(account_id))
        _validate_amount(initial_balance)
        self._balances[account_id] = initial_balance

    def balance(self, account_id: Hashable) -> Number:
        '''Return the current balance of an opened account.'''
        return self._lookup(account_id)

    def transfer(self, from_id: Hashable, to_id: Hashable, amount: Number) -> None:
        '''Move amount from from_id to to_id, or leave all balances unchanged on failure.

        Validation and the snapshot happen before any mutation. If any exception
        is raised while applying the debit and credit, both original balances are
        restored and the exception is re-raised.
        '''
        source_balance = self._lookup(from_id)
        self._lookup(to_id)
        _validate_amount(amount)
        if amount > source_balance:
            raise InsufficientFundsError(
                'insufficient funds: balance ' + repr(source_balance)
                + ', requested ' + repr(amount)
            )

        original_source = self._balances[from_id]
        original_target = self._balances[to_id]
        try:
            self._balances[from_id] = self._balances[from_id] - amount
            self._balances[to_id] = self._balances[to_id] + amount
        except BaseException:
            self._balances[from_id] = original_source
            self._balances[to_id] = original_target
            raise

    def _lookup(self, account_id: Hashable) -> Number:
        try:
            return self._balances[account_id]
        except KeyError:
            raise AccountNotFoundError('account not open: ' + repr(account_id)) from None
