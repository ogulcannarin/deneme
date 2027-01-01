# Shoot Scheduler

A pure-Python film shooting scheduler implemented in `shoot_scheduler.py` using only the standard library.

## Scene

`Scene(id, hours, actors, location, time_of_day, outdoor)`

- `hours` must be greater than 0.
- `time_of_day` must be `day` or `night`.
- `actors` is converted to a frozenset.

Invalid values raise `ValueError` (or `TypeError` for wrong types).

## schedule

`schedule(scenes, actor_days, location_days, day_limit_hours, days, bad_weather_days)`

- `actor_days`: mapping of actor name to the set of day numbers the actor is available.
- `location_days`: mapping of location name to the set of day numbers the location is available.
- `day_limit_hours`: maximum total scene hours per day; must be greater than 0.
- `days`: list of `(day_number, slot)` pairs where slot is `day` or `night`.
- `bad_weather_days`: set of day numbers; outdoor scenes are never placed on these days.

Returns `(plan, unplaced)`:

- `plan` maps day numbers to lists of scene ids, containing only days with at least one scene.
- `unplaced` lists the ids of scenes that could not be placed.

The scheduler first maximises the number of placed scenes. Among those schedules it minimises the sum, over all actors, of the number of distinct days each actor works. Outdoor scenes move to the earliest later day that is available and not a bad-weather day.

The search is exact, so its running time grows exponentially with the number of scenes in the worst case. It is intended for small productions.