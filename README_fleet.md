# Fleet rental module

A standard-library Python 3.10 module (`fleet.py`) that manages an in-memory vehicle rental fleet.

## Rules

- Vehicles are rented only by exact class. A class with no free vehicle is refused with `ValueError`.
- Rental dates are inclusive. A rental ending on day N conflicts with a rental starting on day N.
- Deposits are fixed per class (economy 200, luxury 800 by default).
- Late returns cost 20 per late day by default. Km beyond the rental's `included_km` cost 0.5 per km by default. Both rates can be changed with `set_rates`.
- Mileage is a lifetime total per vehicle. Reaching `mileage_limit` puts the vehicle in maintenance. `release_from_maintenance` resets the total to zero and makes the vehicle available again.
- When a late return blocks a later booking on the same vehicle, that booking is moved to a free vehicle of the same class if one exists. Otherwise it stays on the vehicle and is flagged.

## API

- `Fleet()`
- `add_vehicle(vehicle_id, vehicle_class, mileage_limit)`
- `set_rates(vehicle_class, deposit, late_fee_per_day, km_fee)`
- `rent(vehicle_class, start, end, included_km=0) -> int` returns the rental id.
- `return_vehicle(rental_id, returned_on, mileage_driven) -> dict` returns `late_days`, `extra_charge`, `maintenance`, `moved` and `flagged`.
- `release_from_maintenance(vehicle_id)`
- `vehicle_of(rental_id) -> str`
- `vehicle_status(vehicle_id) -> str` returns `'available'`, `'rented'` or `'maintenance'`.
- `deposit(rental_id) -> number`
