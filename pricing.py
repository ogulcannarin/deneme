from typing import Any, Dict, Optional, Sequence, Tuple

_VAT_PERCENT = 20
_GOLD_PERCENT = 3


class Customer:
    def __init__(self, id: str, tier: str = 'standard') -> None:
        self.id = id
        self.tier = tier


def _line_rate(qty: int) -> int:
    if qty >= 50:
        return 12
    if qty >= 10:
        return 5
    return 0


def price(
    lines: Sequence[Tuple[str, int, int]],
    customer: Customer,
    coupon: Optional[Dict[str, Any]],
    now: int,
) -> Dict[str, Any]:
    subtotal = 0
    line_discount = 0
    for _sku, qty, unit_price in lines:
        if qty < 1:
            raise ValueError('qty must be at least 1')
        gross = qty * unit_price
        subtotal += gross
        line_discount += gross * _line_rate(qty) // 100

    after_lines = subtotal - line_discount

    gold = 0
    if customer.tier == 'gold':
        gold = after_lines * _GOLD_PERCENT // 100

    coupon_ok = False
    coupon_disc = 0
    if coupon is not None and subtotal >= coupon['min_total'] and now <= coupon['valid_until']:
        coupon_ok = True
        coupon_disc = after_lines * coupon['percent'] // 100

    if coupon_ok and coupon_disc >= gold:
        extra = coupon_disc
        applied = True
    else:
        extra = gold
        applied = False

    discount = line_discount + extra
    net = subtotal - discount
    vat = (net * _VAT_PERCENT + 50) // 100
    total = net + vat
    return {
        'subtotal': subtotal,
        'discount': discount,
        'vat': vat,
        'total': total,
        'coupon_applied': applied,
    }
