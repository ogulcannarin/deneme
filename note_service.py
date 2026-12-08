"""Business rules and SQLite persistence for personal notes.

All validation lives in this module. The HTTP layer only maps exceptions to status codes.
"""
from __future__ import annotations

import os
import sqlite3
from typing import Any

MAX_TITLE_LENGTH: int = 100

_SCHEMA: str = (
    "CREATE TABLE IF NOT EXISTS notes ("
    "id INTEGER PRIMARY KEY AUTOINCREMENT, "
    "title TEXT NOT NULL, "
    "content TEXT NOT NULL)"
)


def _clean_title(title: object) -> str:
    """Strip surrounding whitespace and validate the title.

    Raises:
        ValueError: if the title is not a string, is empty after stripping,
            or is longer than MAX_TITLE_LENGTH characters.
    """
    if not isinstance(title, str):
        raise ValueError("title must be a string")
    stripped = title.strip()
    if not stripped:
        raise ValueError("title must not be empty")
    if len(stripped) > MAX_TITLE_LENGTH:
        raise ValueError("title must be at most %d characters" % MAX_TITLE_LENGTH)
    return stripped


def _clean_content(content: object) -> str:
    """Validate note content. Empty content is allowed.

    Raises:
        ValueError: if the content is not a string.
    """
    if not isinstance(content, str):
        raise ValueError("content must be a string")
    return content


def _row_to_dict(row: tuple[Any, ...]) -> dict[str, Any]:
    """Convert a (id, title, content) row into a plain dict."""
    return {"id": int(row[0]), "title": str(row[1]), "content": str(row[2])}


class NoteService:
    """Stores personal notes in a SQLite database file.

    Every operation opens its own connection and closes it in a finally block,
    so one service object can be used safely from several threads and instances.
    """

    def __init__(self, db_path: str) -> None:
        """Create the service and ensure the notes table exists.

        Args:
            db_path: Path of the SQLite database file.

        Raises:
            ValueError: if db_path is empty or not a path-like string.
        """
        if isinstance(db_path, os.PathLike):
            db_path = os.fspath(db_path)
        if not isinstance(db_path, str) or not db_path.strip():
            raise ValueError("db_path must be a non-empty string")
        self._db_path: str = db_path
        conn = self._connect()
        try:
            with conn:
                conn.execute(_SCHEMA)
        finally:
            conn.close()

    def _connect(self) -> sqlite3.Connection:
        """Open a new connection to the database file."""
        return sqlite3.connect(self._db_path, timeout=10.0)

    @staticmethod
    def _fetch(conn: sqlite3.Connection, note_id: int) -> dict[str, Any]:
        """Return the note with the given id.

        Raises:
            KeyError: if no note has this id.
        """
        cursor = conn.execute(
            "SELECT id, title, content FROM notes WHERE id = ?", (note_id,)
        )
        row = cursor.fetchone()
        if row is None:
            raise KeyError(note_id)
        return _row_to_dict(row)

    def create(self, title: str, content: str) -> int:
        """Store a new note and return its integer id.

        Raises:
            ValueError: if the title is invalid or the content is not a string.
        """
        clean_title = _clean_title(title)
        clean_content = _clean_content(content)
        conn = self._connect()
        try:
            with conn:
                cursor = conn.execute(
                    "INSERT INTO notes (title, content) VALUES (?, ?)",
                    (clean_title, clean_content),
                )
                new_id = cursor.lastrowid
            if new_id is None:
                raise RuntimeError("database did not return a row id")
            return int(new_id)
        finally:
            conn.close()

    def get(self, note_id: int) -> dict[str, Any]:
        """Return the note as a dict with keys id, title and content.

        Raises:
            KeyError: if no note has this id.
        """
        conn = self._connect()
        try:
            return self._fetch(conn, note_id)
        finally:
            conn.close()

    def list_notes(self) -> list[dict[str, Any]]:
        """Return all notes ordered by ascending id."""
        conn = self._connect()
        try:
            cursor = conn.execute(
                "SELECT id, title, content FROM notes ORDER BY id ASC"
            )
            return [_row_to_dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()

    def search(self, text: str) -> list[dict[str, Any]]:
        """Return notes whose title contains text, ignoring case, in id order.

        Matching uses str.casefold on both the query and each title, in Python.
        An empty query returns every note.

        Raises:
            ValueError: if text is not a string.
        """
        if not isinstance(text, str):
            raise ValueError("search text must be a string")
        needle = text.casefold()
        notes = self.list_notes()
        if needle == "":
            return notes
        return [note for note in notes if needle in note["title"].casefold()]

    def update(self, note_id: int, title: str, content: str) -> dict[str, Any]:
        """Replace the title and content of a note and return the updated note.

        Raises:
            ValueError: if the title is invalid or the content is not a string.
            KeyError: if no note has this id.
        """
        clean_title = _clean_title(title)
        clean_content = _clean_content(content)
        conn = self._connect()
        try:
            with conn:
                cursor = conn.execute(
                    "UPDATE notes SET title = ?, content = ? WHERE id = ?",
                    (clean_title, clean_content, note_id),
                )
                if cursor.rowcount == 0:
                    raise KeyError(note_id)
            return self._fetch(conn, note_id)
        finally:
            conn.close()

    def delete(self, note_id: int) -> None:
        """Delete a note.

        Raises:
            KeyError: if no note has this id.
        """
        conn = self._connect()
        try:
            with conn:
                cursor = conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
                if cursor.rowcount == 0:
                    raise KeyError(note_id)
        finally:
            conn.close()
