# Meeting Room Booking API

A small in-memory REST API for booking meeting rooms, built with FastAPI. The code lives in `oda_api.py`.

## Running

    pip install fastapi pydantic uvicorn
    uvicorn oda_api:app --reload

`create_app()` returns a new application with empty state on every call. The module-level `app` is `create_app()`.

## Endpoints

- `POST /rooms` creates a room from `name` (1-50 characters after trimming) and `capacity` (integer 1-500). Returns 201. A name that already exists, ignoring case and surrounding spaces, returns 409 `room exists`.
- `GET /rooms` lists rooms sorted by capacity, then id. The optional `min_capacity` integer filters the list.
- `POST /rooms/{id}/bookings` creates a booking with `title`, `start`, `end` (`YYYY-MM-DDTHH:MM`, no time zone) and `attendees`. Checks run in this order: body validation (422), end after start (422), room exists (404), attendees within capacity (409 `room too small`), no time overlap (409 `time conflict`). Bookings are half-open intervals, so a booking may start exactly when another ends.
- `GET /rooms/{id}/bookings` lists a room's bookings sorted by start. The optional `date` (`YYYY-MM-DD`) returns every booking that overlaps that calendar day.
- `DELETE /bookings/{id}` deletes a booking and returns 204.

Booking ids are shared across all rooms and start at 1. Ids are assigned only when a request is accepted.
