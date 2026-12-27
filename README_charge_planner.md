# Charge Planner

A pure-Python module (charge_planner.py) that plans electric vehicle charging under a station-wide power limit and prices the planned energy with night and day tariffs.

## Public API

- ChargeRequest(vehicle_id, energy_kwh, departure_time, power_kw): a charging request. departure_time is an HH:MM string (time-only values wrap to the next day when they are not after the start time) or a naive datetime / ISO datetime string.
- ScheduleEntry(vehicle_id, slot_minutes, slots): the charging schedule of one vehicle. Each slot is a (start, power_kw) pair; the planner produces Slot objects that also allow attribute access.
- plan_charging(requests, power_limit_kw, start_time, slot_minutes, night_hours) returns a ChargePlan with entries keyed by vehicle_id and an unscheduled list of vehicle ids.
- charging_cost(entries, night_hours, night_price, day_price) returns a dict mapping vehicle_id to the total cost.

## Planning rules

1. Requests are processed by departure time, earliest first; ties keep the input order.
2. Only slots that end at or before departure are used. Slots are anchored at start_time and have a fixed length in minutes, which must divide 1440.
3. Night-window slots are used before day slots, earliest first inside each group.
4. Each slot's total power never exceeds the station limit.
5. A request is either fully delivered or left out of the entries and listed in unscheduled. Nothing is reserved for a request that cannot be completed.

The planner is greedy, so it is deterministic but is not guaranteed to find the most complete plan.

## Night hours

night_hours is a (start_hour, end_hour) pair in 0..23. The window wraps midnight when start_hour is greater than end_hour, so (22, 6) covers 22:00 to 05:59. The end hour is exclusive. A slot belongs to the night window when its start hour is inside the window. Equal start and end hours are rejected.

## Pricing

The energy of a slot is power_kw multiplied by slot_minutes divided by 60. Energy is priced at night_price or day_price according to the slot start hour. Arithmetic uses exact fractions and the result is returned as a float.

## Input validation

Invalid values raise ValueError or TypeError: non-positive energy or power, malformed times, departures that are not after the start for full datetimes, empty or duplicate vehicle ids, slot lengths that do not divide one day, and invalid night hours.
