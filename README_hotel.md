# Hotel room booking and pricing

An in-memory Python `Hotel` class for booking room types, seasonal and occupancy-based nightly rates, date-based cancellation penalties and monthly revenue reporting.

## Public API

- `Hotel(room_types, seasons, occupancy_bands, penalty_bands)`
- `book(room_type, check_in, check_out) -> int`: returns the reservation id. Nights are blocked from check-in up to, but not including, check-out.
- `nightly_rate(room_type, night) -> float`: the rate for that night at the current occupancy.
- `cancel(reservation_id, cancel_date) -> float`: returns the penalty amount.
- `monthly_revenue(year, month) -> float`: revenue for the month.

## Configuration

- `room_types`: `{name: room_count}`. A `(room_count, base_price)` pair is also accepted; the base price applies on nights no season covers. The base-price form is an inferred shape and should be confirmed against the request.
- `seasons`: list of `(first_day, last_day, {room_type: price})`, both days inclusive.
- `occupancy_bands`: list of `(occupancy_share, extra_share)`. The highest band reached by the room type's own occupancy applies, and the rate is fixed when the night is booked.
- `penalty_bands`: list of `(min_days_remaining, penalty_share)`. Zero or fewer remaining days use the last band.

## Errors

- `ValueError`: invalid configuration or input, unknown room type, a full night, or an invalid date range or month.
- `KeyError`: unknown reservation id on cancel.
