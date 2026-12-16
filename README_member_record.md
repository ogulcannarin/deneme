# Member directory data layer

Standard-library Python data layer for a member directory.

- `member_record.py`: `Member` record with validation of id, name and phone, and value equality.
- `member_repo.py`: `MemberRepo`, an in-memory store keyed by id, with a pipe-delimited `dump` / `load` text format.
- `member_service.py`: `MemberService`, providing registration, renaming, case-insensitive prefix search and text export/import on top of a repo.

Text format: one `id|name|phone` line per member, ordered by id, joined with newlines and without a trailing newline.
