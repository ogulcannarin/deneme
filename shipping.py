from typing import Any

_BOX_LIMIT = 30000
_BASE_FEE = 4990
_EXTRA_FEE = 750
_FREE_THRESHOLD = 100000
_NO_FREE_CITIES = ('Hakkari', 'Şırnak', 'Sirnak')


def _box_fee(weight: int) -> int:
    if weight <= 1000:
        return _BASE_FEE
    extra = weight - 1000
    started = (extra + 499) // 500
    return _BASE_FEE + _EXTRA_FEE * started


def shipping_fee(order: Any, city: str) -> int:
    totals = order.totals
    if totals is None:
        raise ValueError('order has not been placed')
    net = totals['subtotal'] - totals['discount']
    if net >= _FREE_THRESHOLD and city not in _NO_FREE_CITIES:
        return 0
    full, rest = divmod(order.weight_g, _BOX_LIMIT)
    fee = full * _box_fee(_BOX_LIMIT)
    if rest > 0:
        fee += _box_fee(rest)
    return fee
