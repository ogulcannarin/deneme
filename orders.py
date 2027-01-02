from typing import Any, Dict, List, Optional, Tuple

from audit_log import AuditLog
from catalog import Catalog
from pricing import Customer, price as compute_price
from stock import InsufficientStock, Stock

_MAX_LINES = 25
_MAX_QTY = 999


class InvalidTransition(ValueError):
    pass


class Order:
    def __init__(self, order_id: str, customer: Customer) -> None:
        self.id = order_id
        self.customer = customer
        self.items: List[Tuple[str, int, int]] = []
        self.state = 'draft'
        self.totals: Optional[Dict[str, Any]] = None
        self.weight_g = 0
        self.paid_at: Optional[int] = None
        self.refund_due = 0


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class OrderBook:
    def __init__(self, catalog: Catalog, stock: Stock, log: AuditLog) -> None:
        self.catalog = catalog
        self.stock = stock
        self.log = log
        self._orders: Dict[str, Order] = {}
        self._by_request: Dict[str, str] = {}
        self._counter = 0

    def create(self, customer: Customer) -> Order:
        self._counter += 1
        order_id = 'S' + str(self._counter).zfill(6)
        order = Order(order_id, customer)
        self._orders[order_id] = order
        return order

    def get(self, order_id: str) -> Order:
        return self._orders[order_id]

    def find_by_request(self, request_id: str) -> Optional[Order]:
        order_id = self._by_request.get(request_id)
        if order_id is None:
            return None
        return self._orders[order_id]

    def add_item(self, order_id: str, sku: str, qty: int) -> None:
        order = self.get(order_id)
        if order.state != 'draft':
            raise InvalidTransition('items can only be added to a draft order')
        if not _is_int(qty):
            raise ValueError('qty must be an integer')
        product = self.catalog.get(sku)
        if product.retired:
            raise ValueError('retired product cannot be added: ' + sku)
        index: Optional[int] = None
        current = 0
        for position, (item_sku, item_qty, _unit_price) in enumerate(order.items):
            if item_sku == sku:
                index = position
                current = item_qty
                break
        new_qty = current + qty
        if qty < 1 or new_qty > _MAX_QTY:
            raise ValueError('quantity must be between 1 and 999 per product')
        if index is None:
            if len(order.items) >= _MAX_LINES:
                raise ValueError('an order holds at most 25 distinct products')
            order.items.append((sku, new_qty, product.unit_price))
        else:
            order.items[index] = (sku, new_qty, product.unit_price)

    def place(
        self,
        order_id: str,
        request_id: str,
        now: int,
        actor: str,
        coupon: Optional[Dict[str, Any]] = None,
    ) -> Order:
        if request_id in self._by_request:
            return self._orders[self._by_request[request_id]]
        order = self.get(order_id)
        if order.state != 'draft':
            raise InvalidTransition('only a draft order can be placed')
        if not order.items:
            raise ValueError('cannot place an empty order')
        lines: List[Tuple[str, int, int]] = []
        weight = 0
        for sku, qty, _unit_price in order.items:
            product = self.catalog.get(sku)
            lines.append((sku, qty, product.unit_price))
            weight += product.weight_g * qty
        totals = compute_price(lines, order.customer, coupon, now)
        try:
            for sku, qty, _unit_price in lines:
                self.stock.reserve(order_id, sku, qty, now)
        except InsufficientStock:
            self.stock.release(order_id)
            raise
        order.items = lines
        order.totals = totals
        order.weight_g = weight
        old = order.state
        order.state = 'placed'
        self._by_request[request_id] = order_id
        self.log.append(now, order_id, old, 'placed', actor)
        return order

    def pay(self, order_id: str, now: int, actor: str) -> Order:
        order = self.get(order_id)
        if order.state != 'placed':
            raise InvalidTransition('only a placed order can be paid')
        if not self.stock.confirm(order_id, now):
            raise ValueError('reservation has expired for order ' + order_id)
        old = order.state
        order.state = 'paid'
        order.paid_at = now
        self.log.append(now, order_id, old, 'paid', actor)
        return order

    def _advance(self, order_id: str, expected: str, new_state: str, now: int, actor: str) -> Order:
        order = self.get(order_id)
        if order.state != expected:
            raise InvalidTransition('cannot move from ' + order.state + ' to ' + new_state)
        old = order.state
        order.state = new_state
        self.log.append(now, order_id, old, new_state, actor)
        return order

    def pack(self, order_id: str, now: int, actor: str) -> Order:
        return self._advance(order_id, 'paid', 'packed', now, actor)

    def ship(self, order_id: str, now: int, actor: str) -> Order:
        return self._advance(order_id, 'packed', 'shipped', now, actor)

    def deliver(self, order_id: str, now: int, actor: str) -> Order:
        return self._advance(order_id, 'shipped', 'delivered', now, actor)

    def cancel(self, order_id: str, now: int, actor: str) -> Order:
        order = self.get(order_id)
        if order.state not in ('draft', 'placed', 'paid'):
            raise InvalidTransition('order in state ' + order.state + ' cannot be cancelled')
        old = order.state
        if old == 'paid' and order.totals is not None:
            order.refund_due = order.totals['total']
        else:
            order.refund_due = 0
        self.stock.release(order_id)
        order.state = 'cancelled'
        self.log.append(now, order_id, old, 'cancelled', actor)
        return order
