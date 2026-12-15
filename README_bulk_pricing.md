# Bulk pricing and purchase order

Standard-library-only Python module.

## bulk_pricing.py

`unit_price(base_cents, qty)` returns the per-unit price in cents after a quantity discount:

- qty 1 to 9: no discount
- qty 10 to 49: 10% discount
- qty 50 and above: 20% discount

The result is floored to whole cents using integer division. A negative `base_cents` or a `qty` below 1 raises `ValueError`.

## purchase_order.py

`Order` collects lines by SKU:

- `add_line(sku, base_cents, qty)` adds a line. An empty or whitespace-only SKU raises `ValueError`. Invalid `base_cents` or `qty` also raise `ValueError` at this point. Adding a SKU that already exists adds its quantity to the line and keeps the base price of the first addition.
- `total()` returns the order total in cents. Each line is priced as `unit_price(first base_cents, total qty) * total qty`. An empty order totals 0.
