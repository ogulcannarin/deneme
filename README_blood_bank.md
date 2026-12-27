# Blood Bank Module

A standard-library Python module (`blood_bank.py`) that tracks donated blood units by blood group and expiry date, queues hospital requests, allocates compatible units, and raises low-stock alerts.

## Blood groups

Valid groups: A+, A-, B+, B-, AB+, AB-, O+, O-. Any other group raises `ValueError`.

Compatibility follows the standard ABO/Rh red-cell table. For example, O- donors can serve every group, and AB+ recipients can receive from every group.

## Usage

```python
from datetime import date, timedelta
from blood_bank import BloodBank

bank = BloodBank()
today = date.today()
bank.add_donation('O-', today + timedelta(days=30), 3)
bank.stock('O-', today)              # 3
req = bank.request('Hastane A', 'O-', 2, urgent=True)
bank.process(today)                  # [(req, 'Hastane A', 'O-', 'O-', 2)]
```

## Rules

- **Expiry:** a unit is usable on its expiry date and on no later date. Expired units are never counted in stock and never allocated.
- **Requests:** `request()` only enqueues the request and returns a unique increasing request number. It does not change stock.
- **Allocation:** `process(today)` serves urgent requests first, then the rest in call order. Each request uses compatible usable units, earliest expiry first. A short request is served partially, and the remainder stays pending. Pending remainders are served automatically by later `process()` calls once usable units exist. Adding a donation does not allocate anything by itself.
- **Records:** each record is `(request id, hospital, requested group, donor group, units served)`.
- **Low-stock alerts:** a threshold is set per group with `set_low_stock_threshold(group, threshold)`. No alert is produced for a group without a threshold, or with a threshold of zero. An alert is produced only when usable stock is strictly below the threshold, with the message `LOW STOCK: <group> has <n> units, threshold <t>`.

## Errors

Invalid blood groups, non-date expiry or today values, non-positive units, empty hospital names and negative thresholds raise `ValueError`.