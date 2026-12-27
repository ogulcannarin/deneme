"""In-memory price-time priority matching engine for buy and sell orders."""

from bisect import bisect_left, insort
from collections import deque
from dataclasses import dataclass
from typing import Deque, Dict, List, Optional, Tuple, Union

Price = Union[int, float]
Trade = Tuple[Price, int, int, int]
BookLevel = Tuple[Price, int]

BUY = 'buy'
SELL = 'sell'
LIMIT = 'limit'
MARKET = 'market'


@dataclass
class Order:
    id: int
    side: str
    order_type: str
    price: Optional[Price]
    quantity: int
    remaining: int


def _normalize_side(side: str) -> str:
    if isinstance(side, str):
        normalized = side.strip().lower()
        if normalized in (BUY, SELL):
            return normalized
    raise ValueError(f'side must be \'buy\' or \'sell\', got {side!r}')


def _validate_price(price: Price) -> Price:
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        raise ValueError(f'price must be a number, got {price!r}')
    if price <= 0:
        raise ValueError(f'price must be positive, got {price!r}')
    return price


def _validate_quantity(quantity: int) -> int:
    if isinstance(quantity, bool) or not isinstance(quantity, int):
        raise ValueError(f'quantity must be an integer, got {quantity!r}')
    if quantity <= 0:
        raise ValueError(f'quantity must be positive, got {quantity!r}')
    return quantity


class MatchingEngine:
    """Order book with price-time priority supporting limit and market orders."""

    def __init__(self) -> None:
        self._next_id: int = 1
        self._orders: Dict[int, Order] = {}
        self._bid_levels: Dict[Price, Deque[int]] = {}
        self._ask_levels: Dict[Price, Deque[int]] = {}
        self._bid_prices: List[Price] = []
        self._ask_prices: List[Price] = []
        self._trades: List[Trade] = []

    def submit_limit(self, side: str, price: Price, quantity: int) -> int:
        norm_side = _normalize_side(side)
        checked_price = _validate_price(price)
        checked_qty = _validate_quantity(quantity)
        order = self._create_order(norm_side, LIMIT, checked_price, checked_qty)
        self._match(order, checked_price)
        if order.remaining > 0:
            self._rest(order)
        return order.id

    def submit_market(self, side: str, quantity: int) -> int:
        norm_side = _normalize_side(side)
        checked_qty = _validate_quantity(quantity)
        order = self._create_order(norm_side, MARKET, None, checked_qty)
        self._match(order, None)
        # Unexecuted part of a market order is discarded and never rests.
        order.remaining = 0
        return order.id

    def cancel(self, order_id: int) -> bool:
        order = self._orders.get(order_id)
        if order is None or order.remaining == 0 or order.price is None:
            return False
        levels, prices = self._own_structures(order.side)
        queue = levels[order.price]
        kept = deque(oid for oid in queue if oid != order_id)
        if kept:
            levels[order.price] = kept
        else:
            self._drop_level(levels, prices, order.price)
        order.remaining = 0
        return True

    def remaining(self, order_id: int) -> int:
        order = self._orders.get(order_id)
        if order is None:
            return 0
        return order.remaining

    def book(self) -> Dict[str, List[BookLevel]]:
        bids: List[BookLevel] = [
            (price, self._level_quantity(self._bid_levels[price]))
            for price in reversed(self._bid_prices)
        ]
        asks: List[BookLevel] = [
            (price, self._level_quantity(self._ask_levels[price]))
            for price in self._ask_prices
        ]
        return {'bids': bids, 'asks': asks}

    def trades(self) -> List[Trade]:
        return list(self._trades)

    def _create_order(
        self, side: str, order_type: str, price: Optional[Price], quantity: int
    ) -> Order:
        order = Order(
            id=self._next_id,
            side=side,
            order_type=order_type,
            price=price,
            quantity=quantity,
            remaining=quantity,
        )
        self._next_id += 1
        self._orders[order.id] = order
        return order

    def _own_structures(self, side: str) -> Tuple[Dict[Price, Deque[int]], List[Price]]:
        if side == BUY:
            return self._bid_levels, self._bid_prices
        return self._ask_levels, self._ask_prices

    def _opposite_structures(self, side: str) -> Tuple[Dict[Price, Deque[int]], List[Price]]:
        if side == BUY:
            return self._ask_levels, self._ask_prices
        return self._bid_levels, self._bid_prices

    def _match(self, incoming: Order, limit_price: Optional[Price]) -> None:
        levels, prices = self._opposite_structures(incoming.side)
        while incoming.remaining > 0 and prices:
            # Buys take the lowest ask, sells take the highest bid.
            best = prices[0] if incoming.side == BUY else prices[-1]
            if limit_price is not None:
                if incoming.side == BUY and best > limit_price:
                    break
                if incoming.side == SELL and best < limit_price:
                    break
            queue = levels[best]
            resting = self._orders[queue[0]]
            qty = min(incoming.remaining, resting.remaining)
            incoming.remaining -= qty
            resting.remaining -= qty
            if incoming.side == BUY:
                buy_id, sell_id = incoming.id, resting.id
            else:
                buy_id, sell_id = resting.id, incoming.id
            # Trades execute at the resting (earlier) order's price.
            self._trades.append((best, qty, buy_id, sell_id))
            if resting.remaining == 0:
                queue.popleft()
                if not queue:
                    self._drop_level(levels, prices, best)

    def _rest(self, order: Order) -> None:
        levels, prices = self._own_structures(order.side)
        if order.price not in levels:
            levels[order.price] = deque()
            insort(prices, order.price)
        levels[order.price].append(order.id)

    def _drop_level(
        self, levels: Dict[Price, Deque[int]], prices: List[Price], price: Price
    ) -> None:
        del levels[price]
        index = bisect_left(prices, price)
        del prices[index]

    def _level_quantity(self, queue: Deque[int]) -> int:
        return sum(self._orders[oid].remaining for oid in queue)
