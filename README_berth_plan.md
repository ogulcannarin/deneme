# Berth planning library

A pure-Python (standard library only) module, `berth_plan.py`, that places arriving ships on berths.

## Model

- `Berth(name, length, depth, crane_capacity)`: length, depth and crane capacity must be positive.
- `Ship(ship_id, length, required_depth, cargo, arrival)`: length, required depth, cargo and arrival must be non-negative.
- `Planner(berths, fee_per_hour)`: `fee_per_hour` must be non-negative.

## Placement

- A ship goes to the first berth (in the order given) whose length and depth satisfy it and whose crane capacity still has room in the ship's period.
- Period is `floor(start hour)`. Crane capacity is shared by all ships on the same berth in the same period.
- A ship that fits nowhere is returned with `berth` None and `unplaced` True. No error is raised.

## Arrival updates

- `update_arrival(ship_id, new_arrival)` sets `start = max(new_arrival, planned_start)`, so early arrivals keep the planned start and late arrivals move it.
- The ship keeps its berth. If the new period would exceed the berth's capacity, a `ValueError` is raised and the plan is left unchanged.

## Waiting fee

- `waiting_fee(ship_id) = max(0, start - arrival) * fee_per_hour`.
- Unplaced ships have a fee of zero.
- Unknown ship ids raise `KeyError`.
