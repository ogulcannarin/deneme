# FIFO Stock Ledger

A standard-library-only, FIFO-costed stock ledger. All money amounts are integers in kuruş.

## Modules

- `fifo_lots.py`: `Lot` (immutable qty and unit_cost value object) and `LotQueue` (arrival-ordered FIFO lot queue with `add`, `take_lots`, `take`, `available`, `value`, `lots`).
- `fifo_stock_ledger.py`: `StockLedger` with one FIFO queue per SKU and the operations `receive`, `ship`, `adjust`, `transfer_to` and `report`.

## Behaviour

- `ship` consumes the oldest lots first and adds the cost to the SKU's `cogs`.
- `adjust` with a negative delta consumes lots FIFO and adds the cost to `loss`. A positive delta adds a lot at the unit cost of the newest lot still on hand, and raises `ValueError` if no lot is on hand.
- `transfer_to` moves FIFO-taken lots, with their unit costs, to the tail of the target ledger's queue for the same SKU. It does not change `cogs` or `loss`.
- Unknown SKUs raise `KeyError`. Invalid quantities and insufficient stock raise `ValueError`. A failing call changes nothing, including the other ledger in a transfer.
- `report()` returns, for every SKU ever registered, the keys `on_hand`, `value`, `cogs` and `loss` as integers.
