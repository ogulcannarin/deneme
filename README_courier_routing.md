# courier_routing

A pure-Python standard-library module for courier route planning. It is a library: other code imports and calls its functions. Nothing is started, no I/O is performed and no network is used.

## Model

- `Delivery(id, latitude, longitude, priority, deadline, courier)`: a stop assigned to one courier. A higher `priority` value is visited earlier.
- `Courier(id, latitude, longitude)`: a courier with a depot location. Couriers may also be given as plain ids.
- `travel_minutes(origin, destination, density=1.0, minutes_per_km=1.0)`: haversine distance in km multiplied by the traffic density and by `minutes_per_km`.

## Functions

- `plan_routes(couriers, stops, depot, traffic=None, minutes_per_km=1.0)` returns a dict from courier id to an ordered list of stop ids. Each stop appears only in the route of its own courier. Priority tiers are visited strictly from highest to lowest. Within a tier, the order minimises total travel time. Tiers of up to 10 stops are solved exactly; larger tiers use a nearest-neighbour and 2-opt heuristic that is not guaranteed to be optimal. Unknown courier ids raise `ValueError`.
- `find_late(routes, stops, depot, traffic=None, minutes_per_km=1.0, start_time=0.0)` returns the ids of stops whose planned arrival is strictly after their deadline.
- `replan(routes, late, stops, depot, traffic=None, minutes_per_km=1.0, start_time=0.0)` returns new routes. Each late stop is first moved earlier in its own route. If that is not possible, it is inserted into another courier's route where it arrives on time without adding lateness there. Stops that cannot be saved stay in place.

## Conventions

- `depot` may be a `(latitude, longitude)` tuple used for all couriers, a mapping from courier id to such a tuple or `Courier`, or a `Courier`/point-like value. When `plan_routes` receives `Courier` objects, depot may be `None` and the courier's own location is used.
- `traffic` is a mapping keyed by `(from_stop_id, to_stop_id)`. The density applies to the leg from its start stop to its end stop. Missing legs and legs leaving the depot use 1.0.
- Invalid coordinates, negative values, malformed inputs or unknown stop ids raise `ValueError`.
