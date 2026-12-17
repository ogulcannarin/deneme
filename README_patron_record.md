# Contact directory data layer

A pure-Python, in-memory contact directory built on the standard library.

## Modules

- `patron_record.py`: the `Contact` value object (`id`, `name`, `phone`) with validation on construction.
- `patron_repo.py`: `ContactRepo`, an in-memory store with add, get, update, remove, all, dump and load.
- `patron_service.py`: `ContactService`, which wraps a repo with register, rename, search, export and import_text.

## Text format

Each contact is stored as one line `id|name|phone`, ordered by id and joined with newlines. There is no trailing newline. An empty repository serialises to an empty string.

## Validation rules

- `id` is an integer of at least 1.
- `name` is non-blank and contains neither `|` nor line breaks.
- `phone` is an optional leading `+` followed by 7 to 15 digits.
