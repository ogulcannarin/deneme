def unit_price(base_cents: int, qty: int) -> int:
    """Return the discounted total price in kuruş for one SKU quantity.

    Discounts: 10% for qty >= 10, 20% for qty >= 50, 30% for qty >= 100.
    The discounted price is floored to whole kuruş using integer arithmetic.
    """
    if base_cents < 0:
        raise ValueError("base_cents must be >= 0")
    if qty < 1:
        raise ValueError("qty must be >= 1")
    if qty >= 100:
        pct = 30
    elif qty >= 50:
        pct = 20
    elif qty >= 10:
        pct = 10
    else:
        pct = 0
    return base_cents * (100 - pct) // 100
