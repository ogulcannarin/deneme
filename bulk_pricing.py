"""Quantity-based bulk pricing in whole cents."""


def unit_price(base_cents: int, qty: int) -> int:
    """Return the discounted unit price in cents, floored to whole cents.

    Discounts: qty >= 50 gives 20 percent off, qty >= 10 gives 10 percent off,
    otherwise no discount.
    """
    if base_cents < 0:
        raise ValueError("base_cents must be >= 0")
    if qty < 1:
        raise ValueError("qty must be >= 1")

    if qty >= 50:
        percent = 20
    elif qty >= 10:
        percent = 10
    else:
        percent = 0

    return base_cents * (100 - percent) // 100
