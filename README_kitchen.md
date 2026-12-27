# Restaurant Order and Kitchen Tracking

A pure-Python, in-memory module for restaurant orders.

## Modules

- `kitchen.py`: `Dish` and `Kitchen`.
  - `Dish(name, prep_minutes, ingredients)` holds a dish and the ingredient amounts it needs per portion.
  - `Kitchen(dishes, stock)` keeps a shared ingredient stock and a kitchen queue.
  - `place_order(table, dish_name, quantity)` checks stock for all portions before changing anything. If any ingredient is short, it raises `ValueError` and changes nothing. Otherwise it subtracts the ingredient amounts and queues one entry per portion.
  - `queue()` returns `(table, dish_name, prep_minutes)` tuples, shortest preparation time first.
  - `menu()` returns the names of dishes whose listed ingredients all have stock above zero.
  - `stock` and `stock_level(ingredient)` give read-only views of the stock.
- `bill.py`: `split_bill(total, people)` returns equal shares, one per person.

## Rules

- Orders are never cancelled; ingredients of a placed order stay used.
- Shared ingredients run down with each order, and dishes leave the menu when any listed ingredient reaches zero.
