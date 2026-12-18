# Notes library

A stdlib-only Python notes library made of two modules.

## note_store.py

`NoteStore(path=':memory:')` stores notes in a SQLite database. Pass a file path to keep notes between runs; a new `NoteStore` on the same path sees the saved notes after `close()`.

- `add(title, body, tags)` returns the new id. Ids start at 1 and are never reused, even after deletes. The title is stripped and must not be empty. Tags are stripped, lower-cased, de-duplicated and must match `[a-z0-9-]+`.
- `get(note_id)` returns `{"id", "title", "body", "tags"}` with sorted tags, and raises `KeyError` for unknown ids.
- `update(note_id, title=None, body=None, tags=None)` changes only the given fields. `tags=[]` removes all tags.
- `delete(note_id)`, `all()`, `tag_counts()` and `close()` complete the API.

## note_query.py

`parse_query(text)` splits a query on whitespace into `tags`, `not_tags`, `words` and `not_words`. Use `tag:x` for a required tag, `-tag:x` for an excluded tag, `-word` for an excluded word and `"some phrase"` for a phrase. A quote opens a phrase only at the start of a term. An unterminated quote raises `ValueError`.

`search(store, query)` returns the ascending ids of notes that match every term. Words and phrases match as case-insensitive substrings of the title or the body. An empty query matches every note.
