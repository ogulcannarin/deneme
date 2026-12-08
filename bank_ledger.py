'''Append-only transaction ledger.'''
from __future__ import annotations

from decimal import Decimal
from typing import Optional

from bank_models import TRANSFER, VALID_KINDS, Transaction


class Ledger:
    '''Records successful operations and serves per-account histories.

    Sequence numbers are global, start at 1 and increase by one per record.
    '''

    def __init__(self) -> None:
        '''Create an empty ledger.'''
        self._transactions: list[Transaction] = []
        self._next_seq: int = 1

    def record(
        self,
        kind: str,
        amount: Decimal,
        account_id: int,
        counterparty_id: Optional[int] = None,
    ) -> Transaction:
        '''Append a new entry and return it.

        Raises ValueError for an unknown kind, or for a transfer without a
        counterparty.
        '''
        if kind not in VALID_KINDS:
            raise ValueError('unknown ledger kind: ' + repr(kind))
        if kind == TRANSFER and counterparty_id is None:
            raise ValueError('transfer entries require a counterparty_id')
        entry = Transaction(
            seq=self._next_seq,
            kind=kind,
            amount=amount,
            account_id=account_id,
            counterparty_id=counterparty_id,
        )
        self._transactions.append(entry)
        self._next_seq += 1
        return entry

    def entries(self, account_id: int) -> list[Transaction]:
        '''Return the entries involving the account, ordered by seq.

        A transfer is included for both its sender and its receiver.
        '''
        return [
            entry
            for entry in self._transactions
            if entry.account_id == account_id or entry.counterparty_id == account_id
        ]
