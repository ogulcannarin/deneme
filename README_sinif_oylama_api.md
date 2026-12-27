# Class Poll REST API

A small in-memory FastAPI service for class polls, implemented in sinif_oylama_api.py.

## Running

    uvicorn sinif_oylama_api:app --reload

or build an isolated app with create_app().

## Endpoints

- POST /polls: body {'options': [...]} with at least two unique, non-blank options. Returns 201 with id, options and open (true). Fewer than two options, duplicates, blanks or a missing options key return 422.
- POST /polls/{poll_id}/close: closes the poll. Returns 200 with id and open (false). Unknown poll returns 404.
- POST /polls/{poll_id}/votes: body {'student': '...', 'option': '...'}. Accepted only while the poll is open (409 when closed). The option must belong to the poll (422 otherwise). A student who votes again replaces the earlier vote. Returns 200 with poll_id, student and option.
- GET /polls/{poll_id}/results: returns 409 with no counts while the poll is open. After closing, returns id and counts, with every option present and zero-filled.

## Notes

- All data is kept in memory and is lost when the process stops.
- Results are hidden from everyone, including the teacher, until the poll is closed.
- The teacher is not authenticated, and a closed poll cannot be reopened.
