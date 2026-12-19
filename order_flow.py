from typing import Any


class OrderError(Exception):
    '''Raised when an operation is not allowed in the current order status.'''


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class Order:
    '''Order lifecycle state machine. Failed calls leave the order unchanged.'''

    def __init__(self, order_id: str, items: dict[str, tuple[int, int]]) -> None:
        if not isinstance(items, dict) or not items:
            raise ValueError('items must be a non-empty dict')
        table: dict[str, tuple[int, int]] = {}
        for sku, entry in items.items():
            try:
                quantity, unit_price = entry
            except (TypeError, ValueError) as exc:
                raise ValueError('items entry must be (quantity, unit_price)') from exc
            if not _is_int(quantity) or quantity <= 0:
                raise ValueError('quantity must be a positive int')
            if not _is_int(unit_price) or unit_price < 0:
                raise ValueError('unit price must be a non-negative int')
            table[sku] = (quantity, unit_price)
        self._order_id = order_id
        self._items: dict[str, tuple[int, int]] = table
        self._shipped: dict[str, int] = {sku: 0 for sku in table}
        self._returned: dict[str, int] = {sku: 0 for sku in table}
        self._status = 'created'
        self._refunded = 0
        self._history: list[str] = ['created']

    @property
    def order_id(self) -> str:
        return self._order_id

    @property
    def status(self) -> str:
        return self._status

    def total(self) -> int:
        return sum(quantity * price for quantity, price in self._items.values())

    def refunded(self) -> int:
        return self._refunded

    def history(self) -> list[str]:
        return list(self._history)

    def _set_status(self, new_status: str) -> None:
        if new_status != self._status:
            self._status = new_status
            self._history.append(new_status)

    def _all_shipped(self) -> bool:
        return all(self._shipped[sku] == self._items[sku][0] for sku in self._items)

    def _all_returned(self) -> bool:
        return all(self._returned[sku] == self._items[sku][0] for sku in self._items)

    def pay(self, amount: float) -> None:
        if self._status != 'created':
            raise OrderError('pay is only allowed in status created')
        if isinstance(amount, bool) or not isinstance(amount, (int, float)):
            raise ValueError('amount must be a real number')
        if amount != self.total():
            raise ValueError('amount must equal the order total')
        self._status = 'paid'
        self._history.append('paid')

    def ship(self, sku: str, qty: int) -> None:
        if self._status not in ('paid', 'partially_shipped'):
            raise OrderError('ship is only allowed in status paid or partially_shipped')
        if sku not in self._items:
            raise KeyError(sku)
        if not _is_int(qty) or qty <= 0:
            raise ValueError('qty must be a positive int')
        ordered = self._items[sku][0]
        if self._shipped[sku] + qty > ordered:
            raise ValueError('cannot ship more units than were ordered')
        self._shipped[sku] += qty
        if self._all_shipped():
            self._set_status('shipped')
        else:
            self._set_status('partially_shipped')

    def cancel(self) -> None:
        if self._status == 'created':
            refund = 0
        elif self._status == 'paid':
            refund = self.total()
        else:
            raise OrderError('cancel is only allowed in status created or paid')
        self._refunded += refund
        self._set_status('cancelled')

    def return_items(self, sku: str, qty: int) -> None:
        if self._status not in ('partially_shipped', 'shipped'):
            raise OrderError('return_items is only allowed in status partially_shipped or shipped')
        if sku not in self._items:
            raise KeyError(sku)
        if not _is_int(qty) or qty <= 0:
            raise ValueError('qty must be a positive int')
        available = self._shipped[sku] - self._returned[sku]
        if qty > available:
            raise ValueError('cannot return more units than are shipped and not yet returned')
        unit_price = self._items[sku][1]
        self._returned[sku] += qty
        self._refunded += qty * unit_price
        if self._all_returned():
            self._set_status('returned')
