# change_maker

Standard-library-only Python module for making change from a bounded coin stock.

## API

### `make_change(amount, stock) -> dict[int, int] | None`

- `stock` maps denomination to count. Denominations must be positive integers; counts must be non-negative integers.
- Returns a `{denomination: count}` dict whose values sum exactly to `amount`, never exceed the stock counts, and use the fewest coins. Only denominations with a count above zero appear.
- When several combinations use the fewest coins, the one with more coins of larger denominations is returned (compared from largest to smallest denomination).
- `amount == 0` returns `{}`. Unreachable amounts return `None`.
- Invalid arguments raise `ValueError`. `bool` values are rejected.

The algorithm is an exact bounded-knapsack dynamic program, not a greedy selection.

### `Till(stock)`

Holds a private copy of the stock. Validation follows the same rules as `make_change`.

- `pay(price, given) -> dict[int, int]`: adds the given coins to the stock, computes change `sum(given) - price` from the updated stock, removes the change from the stock, and returns it. If the given amount is below the price or the change cannot be made, `ValueError` is raised and the till is left unchanged.
- `stock() -> dict[int, int]`: returns a fresh copy of the stock without zero-count denominations.
