# Otopark API

A small in-memory parking lot REST API built with FastAPI.

## Module

- `otopark_api.py` exposes `create_app(capacity=20)`, which returns a new application with empty state on every call, and a module-level `app = create_app()` with capacity 20.

## Endpoints

- `POST /entries` with body `{"plate": str, "time": str}` returns 201 with `{id, plate, entry_time}`.
- `POST /exits` with body `{"plate": str, "time": str}` returns 200 with `{id, plate, entry_time, exit_time, minutes, fee}`.
- `GET /status` returns `{capacity, occupied, free, plates}`, with plates sorted alphabetically.
- `GET /vehicles/{plate}/visits` returns all visits of a vehicle in entry order. Open visits have null `exit_time`, `minutes` and `fee`.

## Rules

- Plates have spaces removed and are uppercased. They must be 2 to 15 letters or digits.
- Times use the `YYYY-MM-DDTHH:MM` format with no timezone. The server clock is never used.
- Fees are whole TL. The first 15 minutes are free. Each started hour costs 40 TL. Each started 24-hour block, anchored at the entry time, is capped at 200 TL.
- Errors use the `detail` field: 409 `already inside` or `full`, 404 `not inside` or `unknown vehicle`, 422 for invalid input or `exit before entry`.
