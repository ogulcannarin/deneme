# Medication Cabinet

A small in-memory Python module for tracking the dose times and remaining pill counts of household medicines.

## Contents

- `medication_cabinet.py`
  - `Medication(name, times, remaining)`: stores the name, the dose times as a sorted list of zero-padded 24-hour `HH:MM` strings, and the remaining pill count. `take()` consumes one pill and raises `ValueError` when none are left.
  - `Cabinet()`: keeps medications keyed by name. `add(medication)` stores the object itself, `get(name)` returns it (raising `KeyError` if unknown), and `names()` returns the sorted medicine names.

## Rules

- Times must be exactly five characters in `HH:MM` form, from `00:00` to `23:59`.
- The remaining count must be a non-negative integer.
- Adding a medicine under an existing name replaces the earlier entry.
- Data is kept in memory only and is lost when the program stops.

## Example

```python
from medication_cabinet import Cabinet, Medication

cabinet = Cabinet()
cabinet.add(Medication('aspirin', ['20:30', '08:00'], 3))
aspirin = cabinet.get('aspirin')
aspirin.take()
print(aspirin.times)      # ['08:00', '20:30']
print(aspirin.remaining)  # 2
```
