# Production planner library

A pure Python library (standard library only) that distributes production orders onto machines.

## Types

- `Machine(id, capacity, operational=True)`: capacity is in work units per day; capacity 0 is allowed and receives no orders. Negative capacity raises `ValueError`.
- `Order(id, due_date, work, material, material_qty)`: `work` must be positive and `material_qty` must not be negative; otherwise `ValueError` is raised.

## Functions

- `plan(orders, machines, stock, today) -> Plan`
  - Orders are processed by earliest due date (ties by input order).
  - Each order goes to the operational machine that completes it earliest. Completion is `today + start_day + ceil(work / capacity)` days.
  - Material is taken from `stock` in the same order; an order without enough stock or without a usable machine is listed in `Plan.unplanned`.
  - `Plan.late` lists the ids of planned orders whose completion is after their due date.
- `replan_after_breakdown(p, machine_id, today) -> Plan`
  - `machine_id` must belong to the plan, otherwise `KeyError` is raised.
  - Work completed up to `today` is kept; only remaining work is placed on the other operational machines.
  - Orders finished by `today` are removed from `assignments` but keep their completion date.
  - `Plan.late` is recomputed for the new plan.

## Plan attributes

`assignments` (order id to machine id), `completion` (order id to `datetime.date`), `machines` (id to `Machine`), `late` (list of order ids), `unplanned` (list of order ids that could not be planned).
