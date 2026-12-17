# Contact Directory Data Layer

A standard-library-only Python data layer for a contact directory.

## Modules

- `person_card.py`: the `Contact` value object. It validates id (at least 1), name (not blank, no `|` or line-break characters) and phone (optional leading `+` followed by 7 to 15 digits). Equality compares id, name and phone.
- `person_card_repo.py`: the in-memory `ContactRepo`. It supports add, get, update, remove and all (sorted by id), plus `dump()` and the `ContactRepo.load(text)` classmethod for the line format `id|name|phone`, one record per line, joined by newlines with no trailing newline.
- `person_card_service.py`: the `ContactService`, which wraps a repo and provides register, rename, a case-insensitive prefix search, export and atomic text import.

## Notes

- Names are stored exactly as given; they are not stripped.
- Search sorts by the casefolded name, then by id.
- `import_text` validates the whole text before replacing the repo contents, so invalid input leaves the repo unchanged.
