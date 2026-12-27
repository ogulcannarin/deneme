from __future__ import annotations

from collections.abc import Mapping
from typing import Any, Dict, List, Tuple, Union


def _is_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


class Order:
    def __init__(
        self,
        order_id: int,
        customer: Any,
        garments: Tuple[str, ...],
        order_day: int,
        delivery_day: int,
        urgent: bool,
        price: float,
    ) -> None:
        self.id = order_id
        self.customer = customer
        self.garments = garments
        self.order_day = order_day
        self.delivery_day = delivery_day
        self.urgent = urgent
        self.price = price
        self.collected = False

    @property
    def order_id(self) -> int:
        return self.id

    @property
    def size(self) -> int:
        return len(self.garments)


class Shop:
    def __init__(
        self,
        daily_capacity: int,
        prices: Mapping[str, Tuple[float, int]],
        urgent_fee_percent: Union[int, float] = 0,
    ) -> None:
        if not _is_int(daily_capacity) or daily_capacity < 0:
            raise ValueError('daily_capacity must be a non-negative integer')
        if not _is_number(urgent_fee_percent) or urgent_fee_percent < 0:
            raise ValueError('urgent_fee_percent must be a non-negative number')
        if not isinstance(prices, Mapping):
            raise ValueError('prices must be a mapping of garment type to (price, days)')
        table: Dict[str, Tuple[float, int]] = {}
        for name, spec in prices.items():
            if not isinstance(spec, (tuple, list)) or len(spec) != 2:
                raise ValueError('price entry for %r must be (price, days)' % (name,))
            price, days = spec
            if not _is_number(price) or price < 0:
                raise ValueError('price for %r must be a non-negative number' % (name,))
            if not _is_int(days) or days < 0:
                raise ValueError('days for %r must be a non-negative integer' % (name,))
            table[name] = (float(price), days)
        self._capacity: int = daily_capacity
        self._prices: Dict[str, Tuple[float, int]] = table
        self._fee: float = float(urgent_fee_percent)
        self._orders: List[Order] = []
        self._by_id: Dict[int, Order] = {}
        self._load: Dict[int, int] = {}
        self._next_id: int = 1

    def accept_order(self, customer: Any, garments: Any, day: int, urgent: bool = False) -> Order:
        if not _is_int(day):
            raise ValueError('day must be an integer')
        if isinstance(garments, str):
            names = [garments]
        else:
            names = list(garments)
        if not names:
            raise ValueError('an order must contain at least one garment')

        base = 0.0
        max_days = 0
        for name in names:
            price, days = self._prices[name]
            base += price
            if days > max_days:
                max_days = days

        count = len(names)
        if urgent:
            if count > self._capacity:
                raise ValueError('urgent order exceeds the daily capacity')
            price_total = base + base * self._fee / 100.0
            delivery = day
        else:
            price_total = base
            delivery = day + max_days

        moves, new_load = self._plan(delivery, count, urgent)

        for order, target in moves:
            order.delivery_day = target
        self._load = new_load

        order = Order(
            self._next_id,
            customer,
            tuple(names),
            day,
            delivery,
            bool(urgent),
            float(price_total),
        )
        self._next_id += 1
        self._orders.append(order)
        self._by_id[order.id] = order
        return order

    def _plan(self, delivery: int, count: int, urgent: bool) -> Tuple[List[Tuple[Order, int]], Dict[int, int]]:
        current = self._load.get(delivery, 0)
        need = current + count - self._capacity
        if need > 0 and not urgent:
            raise ValueError('daily capacity exceeded for delivery day %d' % delivery)

        sim: Dict[int, int] = dict(self._load)
        moves: List[Tuple[Order, int]] = []
        if need > 0:
            for order in reversed(self._orders):
                if need <= 0:
                    break
                if order.urgent or order.delivery_day != delivery:
                    continue
                target = delivery + 1
                while sim.get(target, 0) + order.size > self._capacity:
                    target += 1
                sim[delivery] = sim.get(delivery, 0) - order.size
                sim[target] = sim.get(target, 0) + order.size
                need -= order.size
                moves.append((order, target))
            if need > 0:
                raise ValueError('no room for urgent order on delivery day %d' % delivery)

        sim[delivery] = sim.get(delivery, 0) + count
        return moves, sim

    def collect(self, order_id: int) -> Order:
        if order_id not in self._by_id:
            raise KeyError(order_id)
        order = self._by_id[order_id]
        order.collected = True
        return order

    def unclaimed(self, today: int, days: int) -> List[Order]:
        result: List[Order] = []
        for order in self._orders:
            if order.collected:
                continue
            if order.delivery_day >= today:
                continue
            if today - order.delivery_day >= days:
                result.append(order)
        return result

    def daily_report(self, day: int) -> Dict[str, Any]:
        matching = [order for order in self._orders if order.delivery_day == day]
        earnings = round(sum(order.price for order in matching), 2)
        return {'earnings': float(earnings), 'orders': len(matching)}

    def get_order(self, order_id: int) -> Order:
        if order_id not in self._by_id:
            raise KeyError(order_id)
        return self._by_id[order_id]

    def orders(self) -> List[Order]:
        return list(self._orders)

    def delivery_load(self, day: int) -> int:
        return self._load.get(day, 0)
