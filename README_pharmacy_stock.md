# Pharmacy Stock (pharmacy_stock.py)

In-memory pharmacy stock module written in Python using only the standard library.

## Usage

```python
from datetime import date
from pharmacy_stock import Pharmacy

p = Pharmacy()
p.add_stock('Parol', 'B1', date(2027, 3, 1), 20, 5, 'paracetamol')
p.add_stock('Parol2', 'B2', date(2027, 6, 1), 10, 3, 'Paracetamol')

# Returns [(batch, expiry, quantity), ...], earliest expiry first
lots = p.dispense('P1', 'Parol', 10, 10, date(2026, 6, 1))

# Other valid, in-stock medicines with the same active ingredient
p.suggest_equivalent('Parol', date(2026, 6, 1))

# Medicines whose remaining valid stock is strictly below their threshold
p.order_list(date(2026, 6, 1))
```

## Rules

- Batches past their expiry date are never dispensed; expiry equal to today is still valid.
- Dispensing draws from the earliest expiry first and may span several batches.
- A patient cannot receive the same medicine again until `days_supplied` days after the previous dispense.
- A refused dispense raises `ValueError` and changes no stock.
- Equivalent medicines are matched by active ingredient (case and extra spaces are ignored) and are only suggested, never dispensed automatically.
- A medicine is placed on the order list only when its remaining valid stock is strictly below its low-stock threshold.
