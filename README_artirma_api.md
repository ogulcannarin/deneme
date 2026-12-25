# Auction REST API

A small in-memory auction REST API built with FastAPI.

## Module

- `artirma_api.py` exposes `create_app()`, which returns a new application with its own empty in-memory store and ids starting at 1. The module-level `app` is created with `create_app()`.

## Endpoints

- `POST /auctions` creates an auction with `title`, `start_price` and optional `min_step` (default 1). Responds 201.
- `GET /auctions` lists auctions in id order. Optional `status` query parameter (`open` or `closed`).
- `GET /auctions/{id}` returns one auction.
- `POST /auctions/{id}/bids` places a bid with `bidder` and `amount`. Responds 201 with the updated auction.
- `GET /auctions/{id}/bids` lists accepted bids in acceptance order.
- `POST /auctions/{id}/close` closes an auction and returns the winner and price.
- `DELETE /auctions/{id}` deletes an auction that has no bids. Responds 204.

## Bid rules

- The first bid must be at least `start_price`.
- Later bids must be at least the current highest amount plus `min_step`.
- The current highest bidder cannot outbid themselves.
- Checks run in this order: body validation (422), unknown auction (404), closed auction (409), bid rules (409).

Deleted ids are never reused.
