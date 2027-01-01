# Link shortener service

A small standard-library Python link shortener.

## Modules

- `link_service.py`: `LinkService`, an in-memory store with `shorten`, `resolve`, `hits`, `delete` and a read-only `get_url`.
- `link_api.py`: `handle(service, method, path, body=None)`, a pure router that returns `(status, body)` tuples.

## Rules

- URLs must start with `http://` or `https://` (case-sensitive).
- Custom codes are 3-12 characters of lowercase letters and digits.
- Omitted or `None` codes are generated as `lnk1`, `lnk2`, ... using the first code not in use.
- A code that is already in use is rejected with 400 on the API.
- Methods are matched exactly (`GET`, `POST`, `DELETE`).

## Routes

- `POST /links` with `{"url": ..., "code": ...}` returns 201 and `{"code": ...}`.
- `GET /links/<code>` returns 302 and `{"location": ...}` and counts a hit.
- `GET /links/<code>/stats` returns 200 and `{"url": ..., "hits": ...}` without counting a hit.
- `DELETE /links/<code>` returns 204 and `{}`.
- Errors return `{"error": text}`: 400 for invalid data, 404 for unknown routes or codes.
