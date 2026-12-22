# Contact Directory Data Layer

A standard-library-only Python data layer for a contact directory.

## Modules

- `contact_record.py`: the `Contact` record with validation of id, name and phone, and the `validate_name` helper.
- `contact_repo.py`: `ContactRepo`, an in-memory repository with add, get, update, delete, all, dump and load.
- `contact_service.py`: `ContactService`, which wraps a repository and provides register, rename, search, export and import_text.

## Record format

Each record is serialised as one line `id|name|phone`. Records are joined with newlines, with no trailing newline. An empty repository serialises to an empty string.

## Errors

Invalid input raises `ValueError`. Missing ids raise `KeyError`. Failed operations leave the repository unchanged.
