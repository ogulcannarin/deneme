'''Account service: open accounts and move money with atomic validation.'''
from __future__ import annotations

from decimal import Decimal

from bank_ledger import Ledger
from bank_models import (
    DEPOSIT,
    TRANSFER,
    WITHDRAW,
    Account,
    InsufficientFundsError,
    Transaction,
    UnknownAccountError,
    exact_add,
    exact_sub,
)


class AccountService:
    '''In-memory bank account service.

    Every operation validates its inputs and balances completely before any
    state change, and records a ledger entry only when it succeeds.
    '''

    def __init__(self) -> None:
        '''Create a service with no accounts.'''
        self._accounts: dict[int, Account] = {}
        self._ledger: Ledger = Ledger()
        self._next_id: int = 1

    def _get(self, account_id: int) -> Account:
        '''Return the account or raise UnknownAccountError.'''
        account = self._accounts.get(account_id)
        if account is None:
            raise UnknownAccountError(account_id)
        return account

    @staticmethod
    def _validate_amount(amount: object) -> Decimal:
        '''Return the amount as a positive, finite Decimal.

        Ints are converted to Decimal exactly. Other non-Decimal types raise
        TypeError. Zero, negative and non-finite values raise ValueError.
        '''
        if isinstance(amount, bool):
            raise TypeError('amount must be a Decimal')
        if isinstance(amount, int):
            value = Decimal(amount)
        elif isinstance(amount, Decimal):
            value = amount
        else:
            raise TypeError('amount must be a Decimal')
        if not value.is_finite():
            raise ValueError('amount must be a finite number')
        if value <= 0:
            raise ValueError('amount must be positive')
        return value

    def open_account(self, owner: str) -> int:
        '''Open a new account with a zero balance and return its id.'''
        if not isinstance(owner, str):
            raise TypeError('owner must be a string')
        if not owner.strip():
            raise ValueError('owner must not be empty')
        account_id = self._next_id
        self._next_id += 1
        self._accounts[account_id] = Account(
            account_id=account_id,
            owner=owner,
            balance=Decimal('0'),
        )
        return account_id

    def owner(self, account_id: int) -> str:
        '''Return the owner name of the account.'''
        return self._get(account_id).owner

    def balance(self, account_id: int) -> Decimal:
        '''Return the current Decimal balance of the account.'''
        return self._get(account_id).balance

    def deposit(self, account_id: int, amount: Decimal) -> None:
        '''Add a positive amount to the account.'''
        account = self._get(account_id)
        value = self._validate_amount(amount)
        account.balance = exact_add(account.balance, value)
        self._ledger.record(DEPOSIT, value, account_id)

    def withdraw(self, account_id: int, amount: Decimal) -> None:
        '''Remove a positive amount from the account.

        Raises InsufficientFundsError (a ValueError) if the balance is too low.
        '''
        account = self._get(account_id)
        value = self._validate_amount(amount)
        if account.balance < value:
            raise InsufficientFundsError('insufficient funds in account ' + str(account_id))
        account.balance = exact_sub(account.balance, value)
        self._ledger.record(WITHDRAW, value, account_id)

    def transfer(self, from_id: int, to_id: int, amount: Decimal) -> None:
        '''Move a positive amount from one account to another as one ledger entry.

        Raises UnknownAccountError if either account is unknown, ValueError for
        an invalid amount or a transfer to the same account, and
        InsufficientFundsError if the sender lacks funds. Balances are unchanged
        on any failure.
        '''
        sender = self._get(from_id)
        receiver = self._get(to_id)
        value = self._validate_amount(amount)
        if from_id == to_id:
            raise ValueError('cannot transfer to the same account')
        if sender.balance < value:
            raise InsufficientFundsError('insufficient funds in account ' + str(from_id))
        sender.balance = exact_sub(sender.balance, value)
        receiver.balance = exact_add(receiver.balance, value)
        self._ledger.record(TRANSFER, value, from_id, to_id)

    def entries(self, account_id: int) -> list[Transaction]:
        '''Return the ledger entries involving the account, ordered by seq.'''
        self._get(account_id)
        return self._ledger.entries(account_id)
