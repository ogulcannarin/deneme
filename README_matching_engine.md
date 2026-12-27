# Matching Engine

An in-memory order matching engine written in Python with the standard library only.

## Features

- Limit and market orders for the `'buy'` and `'sell'` sides.
- Price-time priority: best price first, then first-come first-served within a price level.
- Trades execute at the price of the resting (earlier) order.
- Partial fills: unexecuted quantity of a limit order rests in the book.
- Market orders never rest; any unexecuted quantity is discarded.
- Cancelling an open or partially filled order removes its remaining quantity from the book.
- Order book view with aggregated quantities per price, and the list of executed trades.

## Usage

```python
from matching_engine import MatchingEngine

engine = MatchingEngine()
sell_id = engine.submit_limit('sell', 101, 5)
buy_id = engine.submit_limit('buy', 102, 3)

engine.trades()     # [(101, 3, buy_id, sell_id)]
engine.remaining(sell_id)  # 2
engine.book()       # {'bids': [], 'asks': [(101, 2)]}

engine.cancel(sell_id)     # True
```

## API

- `submit_limit(side, price, quantity) -> int`: submits a limit order and returns its id.
- `submit_market(side, quantity) -> int`: submits a market order and returns its id.
- `cancel(order_id) -> bool`: cancels the remaining quantity of an open order.
- `remaining(order_id) -> int`: remaining quantity; `0` for filled, cancelled or unknown ids.
- `book() -> dict`: `{'bids': [(price, quantity), ...], 'asks': [(price, quantity), ...]}`, bids from highest to lowest price, asks from lowest to highest.
- `trades() -> list`: executed trades as `(price, quantity, buy_order_id, sell_order_id)` in execution order.

Invalid sides, non-positive prices or quantities raise `ValueError`.
