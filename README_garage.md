# garage.py

A standard-library-only module that manages a multi-level parking garage.

## Usage

```python
from garage import Garage, GarageFull

g = Garage([{'small': 1, 'medium': 1}, {'large': 2}])
level, size = g.park('34ABC1', 'motorcycle', 0)  # (0, 'small')
fee = g.leave('34ABC1', 61)                      # fee in kuruş
print(g.where('34ABC1'))                         # None after leaving
print(g.free(0, 'small'))                        # 1
```

## API

- `Garage(levels)`: each level maps a size (`small`, `medium`, `large`) to a number of spaces. Levels are numbered from 0.
- `park(plate, kind, minute) -> (level, size)`: kinds are `motorcycle`, `car`, `van`. Levels are scanned from 0 and the smallest fitting free size is chosen.
- `leave(plate, minute) -> int`: returns the fee in kuruş.
- `where(plate)`: returns `(level, size)` or `None`.
- `free(level, size)`: returns the number of free spaces.
- `GarageFull`: raised when no fitting space is available.

## Fees

Up to 15 minutes is free. After that the hourly rate applies (motorcycle 100, car 200, van 350 kuruş), with each started hour counted. Each full day costs 2000 kuruş, and the remainder is capped at 2000 kuruş.
