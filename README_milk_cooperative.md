# Milk Cooperative Library

A standard-library-only Python module for a milk cooperative.

## Module

`milk_cooperative.py` provides:

- `Delivery`: an immutable record with `producer_id`, `day`, `tank`, `liters`, `fat_percent`, `price` and the normalized date used for monthly grouping.
- `Cooperative`: an in-memory bookkeeping object.

## Usage

```python
from datetime import date
from milk_cooperative import Cooperative

coop = Cooperative(
    tank_capacities={'A': 2000.0, 'B': 1500.0},
    base_price_per_liter=2.0,
    reference_fat_percent=4.0,
    minimum_fat_percent=3.0,
)

delivery = coop.record_delivery('P1', date(2024, 1, 8), 'A', 100.0, 4.0)
print(delivery.price)  # 200.0
print(coop.stored_amount('A'))  # 100.0
print(coop.monthly_payments(2024, 1))  # {'P1': 200.0}
```

## Rules

- Price is `base_price_per_liter * (fat_percent / reference_fat_percent) * liters`.
- Milk with `fat_percent` below `minimum_fat_percent` is rejected; the minimum itself is accepted.
- Liters must be positive.
- A delivery that would push a tank above its capacity is rejected as a whole; nothing is stored.
- Tank capacity counts only the milk currently in the tank. `empty_tank(tank)` resets its stored amount to 0.0 and leaves recorded deliveries and payments unchanged.
- `monthly_payments(year, month)` sums accepted delivery prices per producer for that month. Month must be 1 to 12.
- Days may be `date`, `datetime`, or ISO date strings such as `'2024-01-08'`.

All state is kept in memory and is lost when the process ends.
