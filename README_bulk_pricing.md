# Bulk Pricing Order Module

This module provides quantity-based bulk pricing and a simple purchase order.

## Modules

- `bulk_pricing.py`: `unit_price(base_cents, qty)` returns the discounted unit price in whole cents. Quantities of 10 or more receive 10 percent off, and quantities of 50 or more receive 20 percent off. The result is floored to whole cents. A negative `base_cents` or a `qty` below 1 raises `ValueError`.
- `purchase_order.py`: `Order` collects SKU lines. Adding the same SKU again sums the quantities and keeps the first base price. `total()` returns the sum over lines of the unit price at the total quantity multiplied by that quantity, in cents. An empty SKU string raises `ValueError`.

## Usage

```python
from purchase_order import Order

order = Order()
order.add_line("a", 1000, 10)
order.add_line("b", 200, 1)
print(order.total())  # 9200
```

The standard library only is used. No network, file, or time access is performed.
