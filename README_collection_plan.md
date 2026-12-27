# Recycling Collection Plan

This module estimates when recycling containers will overflow and plans daily truck routes that empty them before they reach full capacity.

## Module

All public functions live in `collection_plan.py`.

### `predict_full_date(history)`

`history` is a list of `(datetime.date, fill_ratio)` pairs, oldest first, with fill ratios from 0.0 to 1.0. Only readings after the most recent emptying (a drop in fill level) are used. A straight-line trend is fitted over them and the first day the trend reaches 1.0 is returned. Returns `None` when fewer than two usable readings exist or when the fill level does not increase.

### `plan_daily_routes(containers, trucks, day)`

- `containers`: list of `(container_id, due_date, volume)`.
- `trucks`: list of `(truck_id, capacity)`.
- `day`: the route date.

Returns a dict with one key per truck id plus `'unassigned'`. Each value is a sorted list of container ids. Containers whose due date is on or before `day` are overflowing and are listed under `'unassigned'`, as are containers that fit no truck. No truck's total volume exceeds its capacity.

### `reassign_on_breakdown(plan, containers, trucks, day, broken_truck)`

Removes the broken truck's containers from its route and reassigns each one still due after `day` to another truck with enough remaining capacity. Containers that cannot be placed are listed under `'unassigned'`. The broken truck keeps its key with an empty list. The input plan is not modified.

## Errors

Invalid types raise `TypeError`. Invalid values, such as fill ratios outside 0.0 to 1.0, duplicate ids, negative volumes, or unknown trucks, raise `ValueError`.
