# Warehouse and Order Management Core

A standard-library-only Python 3.10 package.

## Modules

- catalog.py: product registry (SKU format AAA-0000, price and weight bounds, retirement, search).
- stock.py: lots with expiry, 900-second reservations, all-or-nothing confirm, release.
- pricing.py: customer tiers, quantity-based line discounts, coupons, VAT, integer money in kurus.
- orders.py: order state machine (draft, placed, paid, packed, shipped, delivered, cancelled) with idempotent place.
- shipping.py: weight-based shipping fees, box splitting and free-shipping threshold.
- audit_log.py: append-only SHA-256 hash chain with copy-based reads and verification.
- reports.py: top products, daily revenue at UTC+3, low stock list.
- importer.py: semicolon-separated order import with line-numbered errors.

## Conventions

- Time is always passed as an integer number of seconds (now).
- Money values are integers in kurus.
- No network, file or system clock access is used.
