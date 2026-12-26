# Lost Items Office API

A small in-memory service for a school lost-and-found office. Found items can be recorded, listed, searched and marked as delivered. Delivering an item twice is refused. All data lives only in memory.

## Files

- `lost_items.py`: the `ItemStore` class that holds the items.
- `kayip_esya_api.py`: the FastAPI REST routes and the stdin command mode.

## Command line mode

Run the program and type commands on standard input:

```
python kayip_esya_api.py
```

Example session:

```
add Mavi sirt cantasi
add anahtar
search SIRT CANTASI
deliver 1
list
```

Available commands: `add <description>`, `list`, `search <query>`, `deliver <id>`. Data is not kept after the program ends.

## REST API

Start the server with uvicorn (install `fastapi`, `pydantic` and `uvicorn` first):

```
uvicorn kayip_esya_api:app --port 8000
```

Examples:

```
curl -X POST http://127.0.0.1:8000/items -H 'Content-Type: application/json' -d '{"description": "kirmizi canta"}'
curl 'http://127.0.0.1:8000/items?q=CANTA'
curl -X POST http://127.0.0.1:8000/items/1/deliver
```

Routes:

- `POST /items` with `{"description": "..."}` returns 201 with `id`, `description` and `delivered`.
- `GET /items` returns all items; `GET /items?q=text` returns items whose description contains the text, ignoring case.
- `POST /items/{id}/deliver` marks an item as delivered. It returns 404 for an unknown id and 409 if the item was already delivered.
