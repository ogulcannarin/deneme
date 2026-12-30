'''Harvest, honey on hand and sale recording.'''

from datetime import date
from typing import Any

from apiary_store_core import EPS, check_date, check_number, check_positive, clean_text


class HoneyMixin:
    '''Honey section of the store: harvests, stock totals and sales.'''

    def add_harvest(self, hive_id: int, kg: float, day: date) -> None:
        '''Record a positive harvest in kg for an existing hive; KeyError if the hive is unknown.'''
        hive = self._find_hive(hive_id)
        amount = check_positive(kg, 'harvest kg')
        check_date(day, 'harvest date')
        self._harvests.append({'hive_id': hive['id'], 'kg': amount, 'date': day})
        self._save()

    def _raw_on_hand(self) -> float:
        '''Return total harvested kg minus total sold kg, before rounding or clamping.'''
        harvested = float(sum(x['kg'] for x in self._harvests))
        sold = float(sum(x['kg'] for x in self._sales))
        return harvested - sold

    def _allocation(self) -> dict[int, float]:
        '''Return the kg left in each hive, drawing sales from hives in id order.'''
        to_draw = float(sum(x['kg'] for x in self._sales))
        result: dict[int, float] = {}
        for hive in sorted(self._hives, key=lambda h: h['id']):
            harvested = float(
                sum(x['kg'] for x in self._harvests if x['hive_id'] == hive['id'])
            )
            take = min(harvested, max(to_draw, 0.0))
            result[hive['id']] = harvested - take
            to_draw -= take
        return result

    def honey_on_hand(self) -> dict[str, Any]:
        '''Return kg on hand per hive name and in total, rounded to two decimals.'''
        allocation = self._allocation()
        per_hive: dict[str, float] = {}
        for hive in sorted(self._hives, key=lambda h: h['id']):
            per_hive[hive['name']] = round(max(allocation[hive['id']], 0.0), 2)
        total = round(max(self._raw_on_hand(), 0.0), 2)
        return {'per_hive': per_hive, 'total': total}

    def add_sale(self, buyer: str, kg: float, price_per_kg: float, day: date, paid: bool) -> None:
        '''Record a sale; refuses more kg than on hand. An unpaid sale creates buyer debt.'''
        clean = clean_text(buyer, 'buyer')
        amount = check_positive(kg, 'sale kg')
        price = check_number(price_per_kg, 'price per kg')
        if price < 0:
            raise ValueError('price per kg must not be negative')
        check_date(day, 'sale date')
        if not isinstance(paid, bool):
            raise ValueError('paid must be true or false')
        on_hand = self._raw_on_hand()
        if amount > on_hand + EPS:
            raise ValueError(f'only {round(max(on_hand, 0.0), 2)} kg of honey on hand')
        self._sales.append({
            'buyer': clean,
            'kg': amount,
            'price_per_kg': price,
            'date': day,
            'paid': paid,
        })
        self._save()
