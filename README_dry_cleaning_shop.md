# Dry Cleaning Shop

An in-memory Python model of a dry-cleaning shop.

## Usage

```python
from dry_cleaning_shop import Shop

prices = {'shirt': (10, 2), 'suit': (30, 4)}
shop = Shop(daily_capacity=50, prices=prices, urgent_fee_percent=50)

order = shop.accept_order('Ayse', ['shirt', 'suit'], day=1)
print(order.id, order.price, order.delivery_day)

shop.collect(order.id)
print(shop.unclaimed(today=10, days=3))
print(shop.daily_report(5))
```

## Rules

- Price: sum of each garment's price. Urgent orders add `urgent_fee_percent` of the price.
- Delivery day: order day plus the longest garment duration; urgent orders are delivered on the order day.
- Capacity: garments per delivery day. A regular order that does not fit is rejected. An urgent order that does not fit moves the most recently added regular orders of that day to the next days with room; prices stay unchanged.
- `unclaimed(today, days)`: uncollected orders whose delivery day is before `today` and at least `days` days ago.
- `daily_report(day)`: total earnings and number of orders whose current delivery day is `day`.
