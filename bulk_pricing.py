# Quantity-discount unit pricing in integer cents.


def unit_price(base_cents: int, qty: int) -> int:
    if base_cents < 0:
        raise ValueError('base_cents must be >= 0')
    if qty < 1:
        raise ValueError('qty must be >= 1')
    if qty >= 50:
        discount_pct = 20
    elif qty >= 10:
        discount_pct = 10
    else:
        discount_pct = 0
    return base_cents * (100 - discount_pct) // 100
