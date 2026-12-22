# Kupon API

A small in-memory discount coupon REST API built with FastAPI.

## Module

The whole implementation lives in kupon_api.py. The function create_app() returns a new FastAPI application with its own empty store on every call. The module-level app = create_app() is provided for direct use, for example with uvicorn kupon_api:app.

## Endpoints

- POST /coupons creates a coupon. Body: code, kind (percent or fixed), value, expires (YYYY-MM-DD), optional min_total (default 0) and optional max_uses (default null, meaning unlimited). Returns 201, or 409 with code exists when the code is already present (case-insensitive).
- GET /coupons/{code} returns the coupon, including the current uses count.
- POST /coupons/{code}/quote takes total, customer and date and returns code, total, discount and payable without changing uses.
- POST /coupons/{code}/redeem takes the same body, applies the coupon and increments uses.

## Rules

- Codes are 3-20 ASCII letters or digits, stored in uppercase and matched case-insensitively.
- Amounts are integers in kuruş. Percent discounts are floored on integer kuruş; fixed discounts are capped at the total.
- Expiry uses the date supplied in the request; the server clock is never read. The last day (date equal to expires) is still valid.
- Quote and redeem check, in order: expired, used up, already used, total too low. Each failure returns 409 with the matching detail.
- Customer names are compared case-insensitively after removing leading and trailing spaces. Spacing inside the name is significant.
- A missing coupon code returns 404 before the body is checked. An invalid code format in the path returns 422. Invalid bodies return 422 and do not change any state.

## Design notes

- Request bodies use strict integer types, so booleans, floats and numeric strings are rejected.
- All routes are async, so they run on the event-loop thread and the in-memory store is not accessed from several threads at once.
