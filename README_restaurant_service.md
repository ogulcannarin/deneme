# Restaurant Order and Kitchen Tracking

A small standard-library Python module for restaurant order and kitchen tracking.

## Contents

- `Menu`: dishes kept in insertion order, each with a preparation time and the ingredients it needs.
  - `add_dish(name, prep_minutes, ingredients)` adds a dish. Ingredients are a mapping of ingredient name to amount.
  - `names()` lists dish names in insertion order.
  - `remove_out_of_stock(stock)` removes every dish that needs an ingredient which is missing or at zero in `stock`, and returns the removed names in menu order.
- `Kitchen(menu, stock)`: receives orders and forwards them to the kitchen.
  - `submit(table, dish)` subtracts the dish's ingredient amounts from `stock`, never letting a value fall below zero, and queues one entry per order.
  - `forward_queue()` returns `(table, dish, prep_minutes)` tuples sorted by preparation time, shortest first. Orders with equal times keep their submission order.
- `split_bill(total, people)` divides a bill into equal shares using integer cents. The first remainder cents go to the first persons, so the shares add up exactly to the total. Each share is a `Decimal` with two decimal places.

## Example

```python
from decimal import Decimal
from restaurant_service import Kitchen, Menu, split_bill

menu = Menu()
menu.add_dish('Pasta', 12, {'flour': 200})
menu.add_dish('Pizza', 15, {'flour': 300, 'cheese': 50})

stock = {'flour': 500, 'cheese': 100}
kitchen = Kitchen(menu, stock)
kitchen.submit('T1', 'Pasta')
kitchen.submit('T2', 'Pizza')
print(kitchen.forward_queue())

print(menu.remove_out_of_stock(stock))
print(split_bill(Decimal('10.00'), 3))
```
