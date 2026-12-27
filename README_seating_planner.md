# Wedding Seating Planner

A Python library module (`seating_planner.py`) that assigns invited guests to tables.

## Functions

- `seat_guests(capacities, guests, families=None, avoid=None, declined=None)` returns a dict mapping each table name to a sorted list of seated guests. It raises `ValueError` and seats nobody when the rules cannot all be met.
- `format_table_list(plan)` returns one line per table in the form `<table name>: <guest>, <guest>`, with table lines sorted by table name and guests sorted alphabetically, joined by newline characters.

## Rules

- Every attending guest sits at exactly one table.
- No table holds more guests than its capacity; a table filled to capacity is accepted.
- Declined guests are removed before seating, so their seats are free for others.
- Families sit together at one table. A family that cannot fit at one table raises `ValueError`.
- Guests listed in `avoid` pairs never share a table. When a family contains such a pair, the family is split so that the pair sits at different tables.
- Inputs are never modified.

## Example

```python
from seating_planner import seat_guests, format_table_list

plan = seat_guests({'T1': 2}, ['B', 'A'])
print(format_table_list(plan))  # T1: A, B
```
