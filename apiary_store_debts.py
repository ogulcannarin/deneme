'''Buyer debt tracking and payment recording.'''

from datetime import date

from apiary_store_core import EPS, check_date, check_positive, clean_text


class DebtsMixin:
    '''Debt section of the store: buyer debts, open debt list and payments.'''

    def _raw_debt(self, buyer: str) -> float:
        '''Return unpaid sales total minus payments for a buyer, before clamping.'''
        owed = float(
            sum(x['kg'] * x['price_per_kg'] for x in self._sales
                if x['buyer'] == buyer and not x['paid'])
        )
        paid = float(sum(x['amount'] for x in self._payments if x['buyer'] == buyer))
        return owed - paid

    def debt(self, buyer: str) -> float:
        '''Return the current debt of a buyer in money, rounded to two decimals (0.0 if none).'''
        clean = clean_text(buyer, 'buyer')
        return round(max(self._raw_debt(clean), 0.0), 2)

    def debts(self) -> dict[str, float]:
        '''Return a mapping of buyer name to debt, listing only debts above 0.'''
        buyers = sorted({x['buyer'] for x in self._sales if not x['paid']})
        result: dict[str, float] = {}
        for buyer in buyers:
            amount = round(max(self._raw_debt(buyer), 0.0), 2)
            if amount > 0:
                result[buyer] = amount
        return result

    def record_payment(self, buyer: str, amount: float, day: date) -> None:
        '''Record a payment that reduces the buyer's debt; refuses it if there is no debt or it exceeds the debt.'''
        clean = clean_text(buyer, 'buyer')
        payment = check_positive(amount, 'payment amount')
        check_date(day, 'payment date')
        owed_now = self._raw_debt(clean)
        if owed_now <= EPS:
            raise ValueError(f'{clean} has no debt')
        if payment > owed_now + EPS:
            raise ValueError(
                f'payment {round(payment, 2)} is above the debt {round(owed_now, 2)}'
            )
        self._payments.append({'buyer': clean, 'amount': payment, 'date': day})
        self._save()
