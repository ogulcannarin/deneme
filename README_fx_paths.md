# fx_paths

Standard-library Python module for currency conversion routing and arbitrage detection.

## Rate semantics

A rate is a tuple `(a, b, r)` meaning one unit of `a` buys `r` units of `b`. Rates are one-directional. When the same ordered pair appears more than once, the highest rate is used. Every rate must be greater than 0; otherwise `ValueError` is raised.

## API

- `best_rate(rates, source, target)` returns `(total_rate, route)` for the highest-product route from `source` to `target` that never visits a currency twice. If `source == target`, it returns `(1.0, [source])`. It raises `KeyError` when `source` or `target` appears in no rate (the equal-currency case is checked first), and `ValueError` when no route exists.
- `find_arbitrage(rates)` returns a simple cycle whose product exceeds `1 + 1e-9`, written as a list that starts and ends with the same currency, or `None` if there is none. A self-rate above the threshold is reported as `[X, X]`.

## Method

Both functions use exact subset dynamic programming over currency subsets, which is practical for about 12 currencies. Ties in `best_rate` are resolved by the first route found.
