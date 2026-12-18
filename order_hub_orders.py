from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING, Any, Mapping

if TYPE_CHECKING:
    from order_hub_payment import PaymentService
    from order_hub_stock import StockService


@dataclass(frozen=True)
class Order:
    id: int
    items: tuple[tuple[str, int], ...]
    total: float
    status: str


def _is_positive_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value > 0


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class OrderService:
    def __init__(
        self,
        stock: StockService,
        payments: PaymentService,
        prices: Mapping[str, float],
    ) -> None:
        if not isinstance(prices, Mapping):
            raise ValueError('prices must be a mapping of sku to unit price')
        checked: dict[str, float] = {}
        for sku, price in prices.items():
            if not isinstance(sku, str) or not sku:
                raise ValueError('price sku must be a non-empty string')
            if not _is_number(price) or price <= 0:
                raise ValueError(f'price for {sku!r} must be a positive number')
            checked[sku] = price
        self._stock: Any = stock
        self._payments: Any = payments
        self._prices: dict[str, float] = checked
        self._orders: dict[int, Order] = {}
        self._next_id: int = 1

    def _normalize_items(self, items: Mapping[str, int]) -> tuple[tuple[str, int], ...]:
        if not isinstance(items, Mapping) or not items:
            raise ValueError('items must be a non-empty mapping of sku to quantity')
        pairs: list[tuple[str, int]] = []
        for sku, quantity in items.items():
            if sku not in self._prices:
                raise ValueError(f'unknown sku {sku!r}')
            if not _is_positive_int(quantity):
                raise ValueError(f'quantity for {sku!r} must be a positive integer')
            pairs.append((sku, quantity))
        return tuple(pairs)

    def create_order(self, items: Mapping[str, int]) -> Order:
        normalized = self._normalize_items(items)
        total: float = sum(self._prices[sku] * quantity for sku, quantity in normalized)
        order_id = self._next_id
        # Raises ValueError on insufficient stock; no id is consumed in that case.
        self._stock.reserve(order_id, dict(normalized))
        try:
            accepted = self._payments.charge(order_id, total)
        except Exception:
            self._stock.release(order_id)
            raise
        if accepted:
            status = 'paid'
        else:
            self._stock.release(order_id)
            status = 'cancelled'
        order = Order(id=order_id, items=normalized, total=total, status=status)
        self._orders[order_id] = order
        self._next_id += 1
        return order

    def get_order(self, order_id: int) -> Order:
        if not _is_positive_int(order_id) or order_id not in self._orders:
            raise KeyError(order_id)
        return self._orders[order_id]

    def cancel_order(self, order_id: int) -> Order:
        order = self.get_order(order_id)
        if order.status == 'cancelled':
            raise ValueError(f'order {order_id} is already cancelled')
        if order.status == 'paid':
            self._payments.refund(order_id)
        self._stock.release(order_id)
        cancelled = replace(order, status='cancelled')
        self._orders[order_id] = cancelled
        return cancelled
