# Gonullu Vardiya API

A small in-memory FastAPI service for scheduling volunteer shifts.

## Files

- shift_book.py: the ShiftBook domain class (open_shift, sign_up, withdraw, get).
- gonullu_api.py: the FastAPI application exposing the routes.

## Endpoints

- POST /shifts: open a shift with event, start, end and capacity. Returns 201.
- GET /shifts/{id}: fetch a shift and its volunteers. Returns 404 if unknown.
- POST /shifts/{id}/signup: sign up a volunteer with a JSON body {"volunteer": name}. Returns 200, 409 when the shift is full, the volunteer is already signed up, or the volunteer holds an overlapping shift.
- DELETE /shifts/{id}/signup/{name}: withdraw a volunteer, freeing a place. Returns 200, or 404 if the volunteer is not signed up.

## Rules

- Shifts whose intervals only touch (one ends when the other starts) do not conflict.
- Any partial or full time overlap between a volunteer's shifts is refused.
- Data lives in process memory only.

## Running

Run with an ASGI server that serves gonullu_api:app, for example uvicorn gonullu_api:app.
