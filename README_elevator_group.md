# Elevator group controller

An in-memory Python controller that dispatches hall calls across a group of elevators in one building.

## Module

`elevator_group.py` provides the class `ElevatorGroup(floors, capacities)`.

- `floors` is the number of floors, numbered 0 to floors-1. It must be at least 1.
- `capacities` is a non-empty list with one person limit per elevator, each at least 1. Elevator ids are the list indices.
- All elevators start at floor 0, empty and in service.

## Behaviour

- `call_hall(floor, direction)` records a hall call with direction `'up'` or `'down'`. It is given to the nearest in-service elevator with spare cabin capacity. Distance is the absolute floor difference, and ties go to the lower id. The chosen id is returned. If no elevator is eligible, the call waits and `None` is returned.
- `press_cabin(eid, floor)` records a cabin call on that elevator only. Cabin calls are never moved.
- `board(eid, count)` and `alight(eid, count)` change occupancy. Boarding beyond the limit and alighting more people than are inside raise `ValueError` and leave the count unchanged. Alighting frees capacity, so waiting hall calls are assigned immediately in arrival order.
- `arrive(eid, floor)` moves the elevator and clears its cabin call and its hall calls at that floor.
- `set_out_of_service(eid, True)` moves that elevator's hall calls, as `(floor, direction, new_id)` tuples, to other in-service elevators with room. Calls that cannot be moved stay on the car. Cabin calls stay on the car. `set_out_of_service(eid, False)` returns the car to service and assigns waiting calls.
- `pending_hall_calls(eid)`, `pending_cabin_calls(eid)`, `occupancy(eid)`, `current_floor(eid)` and `is_in_service(eid)` expose the state.
- All invalid floors, directions, elevator ids and counts raise `ValueError`.
