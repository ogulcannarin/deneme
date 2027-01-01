"""Installment section: fee splitting, payments and overdue lookups."""

from datetime import date

from store_core import BaseRecords, add_months


class InstallmentMixin(BaseRecords):
    '''Installment records; mixed into Store.'''

    def create_installments(
        self, candidate_id: int, total: int, count: int, first_due: date
    ) -> list[int]:
        '''Split total into count monthly installments and return their ids.

        The leftover of an uneven split is added to the last installment.
        Raises ValueError for count below 1 and KeyError for an unknown
        candidate.
        '''
        self._ensure_exists('candidates', candidate_id, 'candidate')
        if not isinstance(count, int) or count < 1:
            raise ValueError('installment count must be at least 1')
        if not isinstance(total, int) or total < 0:
            raise ValueError('total must be a whole, non-negative amount')
        base, leftover = divmod(total, count)
        amounts = [base] * count
        amounts[-1] += leftover
        ids: list[int] = []
        with self._conn:
            for index, amount in enumerate(amounts):
                due = add_months(first_due, index)
                cursor = self._conn.execute(
                    'INSERT INTO installments (candidate_id, amount, due_date) '
                    'VALUES (?, ?, ?)',
                    (candidate_id, amount, due.isoformat()),
                )
                ids.append(int(cursor.lastrowid))
        return ids

    def installments_of(self, candidate_id: int) -> list[tuple[int, int, date]]:
        '''Return (id, amount, due_date) for a candidate in due order.

        Raises KeyError for an unknown candidate.
        '''
        self._ensure_exists('candidates', candidate_id, 'candidate')
        rows = self._conn.execute(
            'SELECT id, amount, due_date FROM installments '
            'WHERE candidate_id = ? ORDER BY due_date, id',
            (candidate_id,),
        ).fetchall()
        return [
            (int(row_id), int(amount), date.fromisoformat(due))
            for row_id, amount, due in rows
        ]

    def pay_installment(self, installment_id: int, paid_on: date) -> None:
        '''Mark an installment as paid on the given date.

        Raises KeyError for an unknown installment, ValueError when the
        date is not a date or the installment is already paid.
        '''
        row = self._conn.execute(
            'SELECT paid_on FROM installments WHERE id = ?', (installment_id,)
        ).fetchone()
        if row is None:
            raise KeyError(f'unknown installment {installment_id}')
        if not isinstance(paid_on, date):
            raise ValueError('payment date must be a date')
        if row[0] is not None:
            raise ValueError('installment already paid')
        with self._conn:
            self._conn.execute(
                'UPDATE installments SET paid_on = ? WHERE id = ?',
                (paid_on.isoformat(), installment_id),
            )

    def overdue_installments(self, on: date) -> list[tuple[int, int, date, int]]:
        '''Return unpaid installments due before the given date.

        Each item is (candidate_id, installment_id, due_date, amount), ordered
        by due date.
        '''
        rows = self._conn.execute(
            'SELECT candidate_id, id, due_date, amount FROM installments '
            'WHERE paid_on IS NULL AND due_date < ? ORDER BY due_date, id',
            (on.isoformat(),),
        ).fetchall()
        return [
            (int(candidate_id), int(row_id), date.fromisoformat(due), int(amount))
            for candidate_id, row_id, due, amount in rows
        ]
