# Flight connections

A small standard-library-only Python package for storing flight legs and searching connecting trips. Times are integer minutes from the start of the week.

## Modules

- `flight_legs.py`: the frozen `Leg` dataclass (validated on construction) and `clock(minutes)`, which formats a time as `HH:MM` with a `+N` suffix for day N >= 1.
- `flight_board.py`: the `Board` class with `add`, `cancel` and `departures(airport, after=0)`.
- `trip_search.py`: `find_trip(board, origin, dest, ready_at, min_connection)`, which returns the trip that arrives earliest (ties: fewest legs, then latest first departure), and `describe(trip)`, which renders a trip as text.

## Rules

- A connection is valid when the next departure is at least `min_connection` minutes after the previous arrival, and it departs from the airport where the previous leg arrived.
- Airport codes are compared case-sensitively.
- `find_trip` never modifies the board.
- A negative `min_connection` raises `ValueError`.
