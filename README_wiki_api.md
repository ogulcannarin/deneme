# Wiki API

A small in-memory wiki REST API with revision history, built with FastAPI.

## Module

- `wiki_api.py` exposes `create_app()`, which returns a new, empty application, and a module-level `app = create_app()`.
- Each application keeps its own page store, so pages never leak between apps.

## Endpoints

- `PUT /pages/{slug}`: creates a page (201) or appends a revision (200). Identical title and body add no revision.
- `GET /pages/{slug}`: current page.
- `GET /pages`: all pages with slug, title and revision, sorted by slug.
- `GET /pages/{slug}/revisions`: revision list, oldest first.
- `GET /pages/{slug}/revisions/{n}`: content of one revision.
- `POST /pages/{slug}/revert/{n}`: appends revision `n` as a new revision.
- `DELETE /pages/{slug}`: removes the page and its history (204).
- `GET /search?q=...`: case-insensitive match on current title or body; `q` must be at least 2 characters.

## Slugs

A slug is lowercase letter or digit groups joined by single hyphens, at most 50 characters (for example `kurulum` or `api-rehberi-2`).

## Concurrency

All route handlers are `async def` and do not await internally, so each request runs atomically on the event loop and revision numbers cannot collide.
