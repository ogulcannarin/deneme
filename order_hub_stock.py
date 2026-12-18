from __future__ import annotations

from typing import Mapping


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _check_sku(sku: object) -> None:
    if not isinstance(sku, str) or not sku:
        raise ValueError('sku must be a non-empty string')


class StockService:
    def __init__(self) -> None:
        self._stock: dict[str, int] = {}
        self._reservations: dict[int, dict[str, int]] = {}

    def add_stock(self, sku: str, quantity: int) -> None:
        _check_sku(sku)
        if not _is_positive_int(quantity):
            raise ValueError('quantity must be a positive integer')
        self._stock[sku] = self._stock.get(sku, 0) + quantity

    def available(self, sku: str) -> int:
        return self._stock.get(sku, 0)

    def reserve(self, order_id: int, items: Mapping[str, int]) -> None:
        if not _is_positive_int(order_id):
            raise ValueError('order_id must be a positive integer')
        if order_id in self._reservations:
            raise ValueError(f'order {order_id} already has a reservation')
        if not isinstance(items, Mapping) or not items:
            raise ValueError('items must be a non-empty mapping of sku to quantity')
        requested: dict[str, int] = {}
        for sku, quantity in items.items():
            _check_sku(sku)
            if not _is_positive_int(quantity):
                raise ValueError(f'quantity for {sku!r} must be a positive integer')
            requested[sku] = quantity
        for sku, quantity in requested.items():
            present = self._stock.get(sku, 0)
            if present < quantity:
                raise ValueError(
                    f'insufficient stock for {sku!r}: requested {quantity}, available {present}'
                )
        for sku, quantity in requested.items():
            self._stock[sku] -= quantity
        self._reservations[order_id] = requested

    def release(self, order_id: int) -> None:
        reserved = self._reservations.pop(order_id, None)
        if reserved is None:
            raise KeyError(order_id)
        for sku, quantity in reserved.items():
            self._stock[sku] = self._stock.get(sku, 0) + quantity
