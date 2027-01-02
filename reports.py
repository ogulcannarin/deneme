from datetime import date, datetime, timedelta
from typing import Any, List, Sequence, Tuple

_EPOCH = datetime(1970, 1, 1)
_UTC_OFFSET_SECONDS = 3 * 3600


def _local_day(ts: int) -> date:
    return (_EPOCH + timedelta(seconds=ts + _UTC_OFFSET_SECONDS)).date()


def top_products(orders: Sequence[Any], n: int) -> List[Tuple[str, int]]:
    totals: dict = {}
    for order in orders:
        if order.state != 'delivered':
            continue
        for sku, qty, _unit_price in order.items:
            totals[sku] = totals.get(sku, 0) + qty
    ranked = sorted(totals.items(), key=lambda pair: (-pair[1], pair[0]))
    return ranked[:n]


def daily_revenue(orders: Sequence[Any], day: str) -> int:
    target = date.fromisoformat(day)
    total = 0
    for order in orders:
        if order.paid_at is None or order.state == 'cancelled':
            continue
        if _local_day(order.paid_at) == target:
            total += order.totals['total']
    return total


def low_stock(stock: Any, threshold: int, now: int) -> List[str]:
    result = []
    for sku in sorted(stock.skus()):
        if stock.available(sku, now) < threshold:
            result.append(sku)
    return result
