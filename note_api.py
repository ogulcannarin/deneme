"""FastAPI REST layer for personal notes.

The routes only translate HTTP requests into NoteService calls and service
exceptions into status codes: ValueError becomes 422 and KeyError becomes 404.
"""

from typing import Any

from fastapi import FastAPI, HTTPException, Query, Response
from pydantic import BaseModel

from note_service import NoteService


class NoteCreate(BaseModel):
    """Request body for POST /notes. Content may be omitted and defaults to empty."""

    title: str
    content: str = ""


class NoteUpdate(BaseModel):
    """Request body for PUT /notes/{id}. Both fields are required."""

    title: str
    content: str


class NoteOut(BaseModel):
    """Note returned by the API."""

    id: int
    title: str
    content: str


def _invalid(exc: ValueError) -> HTTPException:
    """Build a 422 response from a service validation error."""
    return HTTPException(status_code=422, detail=str(exc))


def _not_found() -> HTTPException:
    """Build a 404 response for an unknown note id."""
    return HTTPException(status_code=404, detail="Note not found")


def create_app(db_path: str) -> FastAPI:
    """Create the FastAPI application backed by the SQLite file at db_path."""
    service = NoteService(db_path)
    app = FastAPI(
        title="Not Defteri API",
        version="1.0.0",
        description="REST API for personal notes stored in SQLite.",
    )

    @app.post("/notes", status_code=201, response_model=NoteOut)
    def create_note(payload: NoteCreate) -> Any:
        """Create a note and return it with its new id."""
        try:
            new_id = service.create(payload.title, payload.content)
            return service.get(new_id)
        except ValueError as exc:
            raise _invalid(exc) from exc

    @app.get("/notes", response_model=list[NoteOut])
    def list_notes() -> Any:
        """List all notes in id order."""
        return service.list_notes()

    @app.get("/notes/search", response_model=list[NoteOut])
    def search_notes(q: str = Query(default="")) -> Any:
        """Return notes whose title contains q, ignoring case. An empty q returns all notes."""
        try:
            return service.search(q)
        except ValueError as exc:
            raise _invalid(exc) from exc

    @app.get("/notes/{note_id}", response_model=NoteOut)
    def get_note(note_id: int) -> Any:
        """Return one note by id."""
        try:
            return service.get(note_id)
        except KeyError as exc:
            raise _not_found() from exc

    @app.put("/notes/{note_id}", response_model=NoteOut)
    def update_note(note_id: int, payload: NoteUpdate) -> Any:
        """Replace the title and content of a note."""
        try:
            return service.update(note_id, payload.title, payload.content)
        except ValueError as exc:
            raise _invalid(exc) from exc
        except KeyError as exc:
            raise _not_found() from exc

    @app.delete("/notes/{note_id}", status_code=204, response_class=Response)
    def delete_note(note_id: int) -> Response:
        """Delete a note. Responds with 204 and no body."""
        try:
            service.delete(note_id)
        except KeyError as exc:
            raise _not_found() from exc
        return Response(status_code=204)

    return app
