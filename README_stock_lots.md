# FIFO Stock Ledger

A pure standard-library FIFO cost-tracking stock ledger for a warehouse depot. All amounts are integer kurus.

## Modules

- `stock_lots.py`: `Lot` (qty and unit_cost, validated) and `LotQueue` (arrival-ordered lots with FIFO consumption).
- `stock_ledger.py`: `StockLedger`, which keeps one FIFO queue per SKU and tracks COGS and loss totals.

## Operations

- `receive(sku, qty, unit_cost)` adds a new lot.
- `ship(sku, qty)` consumes stock FIFO, returns the cost and adds it to COGS.
- `adjust(sku, delta)` with a negative delta consumes stock FIFO and books the cost as loss. With a positive delta it adds units priced at the unit cost of the newest lot still on hand.
- `transfer_to(other, sku, qty)` moves FIFO pieces, keeping their unit costs and order, to the end of the destination queue. COGS and loss are not affected.
- `report()` returns, for every SKU ever seen, `on_hand`, `value`, `cogs` and `loss`.

All invalid operations raise `ValueError` or `KeyError` and leave every ledger unchanged.
