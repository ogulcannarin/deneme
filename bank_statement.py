'''Account statement report built from the ledger.'''
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Optional

from bank_models import DEPOSIT, WITHDRAW, exact_add, exact_sub
from bank_service import AccountService


@dataclass(frozen=True)
class StatementLine:
    '''One statement row: an operation and the balance right after it.'''

    seq: int
    kind: str
    amount: Decimal
    balance_after: Decimal
    account_id: int
    counterparty_id: Optional[int]


class StatementReport:
    '''Builds statements for an account.'''

    @classmethod
    def build(cls, service: AccountService, account_id: int) -> list[StatementLine]:
        '''Return the account's entries in seq order with the running balance.

        Raises KeyError (UnknownAccountError) for an unknown account.
        '''
        history = service.entries(account_id)
        running = Decimal('0')
        lines: list[StatementLine] = []
        for entry in history:
            if entry.kind == DEPOSIT:
                running = exact_add(running, entry.amount)
            elif entry.kind == WITHDRAW:
                running = exact_sub(running, entry.amount)
            elif entry.account_id == account_id:
                running = exact_sub(running, entry.amount)
            else:
                running = exact_add(running, entry.amount)
            lines.append(
                StatementLine(
                    seq=entry.seq,
                    kind=entry.kind,
                    amount=entry.amount,
                    balance_after=running,
                    account_id=entry.account_id,
                    counterparty_id=entry.counterparty_id,
                )
            )
        return lines
