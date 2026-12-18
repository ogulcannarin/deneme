from __future__ import annotations

from typing import Optional


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class PaymentService:
    def __init__(self, limit: Optional[float] = None) -> None:
        if limit is not None and (not _is_number(limit) or limit < 0):
            raise ValueError('limit must be a non-negative number or None')
        self._limit: Optional[float] = limit
        self._charges: dict[int, float] = {}
        self._refunded: set[int] = set()

    def charge(self, order_id: int, amount: float) -> bool:
        if not _is_positive_int(order_id):
            raise ValueError('order_id must be a positive integer')
        if not _is_number(amount) or amount <= 0:
            raise ValueError('amount must be a positive number')
        if order_id in self._charges:
            raise ValueError(f'order {order_id} has already been charged')
        if self._limit is not None and amount > self._limit:
            return False
        self._charges[order_id] = amount
        return True

    def is_paid(self, order_id: int) -> bool:
        return order_id in self._charges and order_id not in self._refunded

    def is_refunded(self, order_id: int) -> bool:
        return order_id in self._refunded

    def refund(self, order_id: int) -> None:
        if not _is_positive_int(order_id) or order_id not in self._charges:
            raise KeyError(order_id)
        if order_id in self._refunded:
            raise ValueError(f'order {order_id} has already been refunded')
        self._refunded.add(order_id)
