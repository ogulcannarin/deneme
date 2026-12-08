'''Domain models and exceptions for the bank account system.'''
from __future__ import annotations

import decimal
from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

DEPOSIT: str = 'deposit'
WITHDRAW: str = 'withdraw'
TRANSFER: str = 'transfer'
VALID_KINDS: frozenset[str] = frozenset({DEPOSIT, WITHDRAW, TRANSFER})

# Exact arithmetic context: addition and subtraction never round, so balances
# and running totals keep every digit of the amounts given.
_EXACT: decimal.Context = decimal.Context(
    prec=decimal.MAX_PREC,
    Emax=decimal.MAX_EMAX,
    Emin=decimal.MIN_EMIN,
)


def exact_add(left: Decimal, right: Decimal) -> Decimal:
    '''Return left + right without rounding.'''
    return _EXACT.add(left, right)


def exact_sub(left: Decimal, right: Decimal) -> Decimal:
    '''Return left - right without rounding.'''
    return _EXACT.subtract(left, right)


class InsufficientFundsError(ValueError):
    '''Raised when an account does not hold enough money for an operation.'''


class UnknownAccountError(KeyError):
    '''Raised when an account identifier does not refer to a known account.'''


@dataclass
class Account:
    '''A bank account holding a Decimal balance.'''

    account_id: int
    owner: str
    balance: Decimal = Decimal('0')


@dataclass(frozen=True)
class Transaction:
    '''An immutable ledger record of one successful operation.

    For transfers, account_id is the sending account and counterparty_id is the
    receiving account. For deposits and withdrawals counterparty_id is None.
    '''

    seq: int
    kind: str
    amount: Decimal
    account_id: int
    counterparty_id: Optional[int] = None
