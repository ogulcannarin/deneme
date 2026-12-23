# Dolap API

A small in-memory REST API for parcel delivery lockers, built with FastAPI.

## Module

The implementation lives in `dolap_api.py`.

- `create_app()` returns a new, empty FastAPI application. Each call has its own lockers, parcels and id counters.
- `app` is a module-level application created with `create_app()`.

The server clock is never used. Every date is supplied in the request as `YYYY-MM-DD`.

## Sizes

Locker and parcel sizes are `S`, `M` and `L`, ordered from smallest to largest. A parcel fits into a locker of its own size or a larger one. It is placed in the smallest fitting free locker, and ties go to the lowest locker id.

## Endpoints

- `POST /lockers` with `{"size": "S" | "M" | "L"}` creates a locker (201).
- `GET /lockers` lists all lockers in id order, with `parcel_id` set while occupied.
- `POST /parcels` with `{"size", "recipient", "date"}` stores a parcel (201). It returns 409 `no free locker` when nothing fits.
- `POST /parcels/{id}/pickup` with `{"code", "date"}` releases the locker. The response contains `parcel_id`, `days` and `fee`. The fee is 10 per day after the first 3 free days.
- `GET /parcels?date=YYYY-MM-DD` lists parcels not yet picked up for more than 3 days, sorted by days descending and then by id.

## Error handling

For pickups, a missing parcel returns 404 first. After that the body is validated, followed by the checks for already picked up (409), wrong code (403) and a pickup date before the drop-off date (422). Invalid input returns 422 and leaves all state unchanged.
