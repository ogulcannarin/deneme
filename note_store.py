"""SQLite-backed storage for notes."""

from __future__ import annotations

import re
import sqlite3
from typing import Any, Iterable

_TAG_PATTERN = re.compile('[a-z0-9-]+')

_SCHEMA = (
    'CREATE TABLE IF NOT EXISTS notes ('
    'id INTEGER PRIMARY KEY AUTOINCREMENT, '
    'title TEXT NOT NULL, '
    'body TEXT NOT NULL)',
    'CREATE TABLE IF NOT EXISTS note_tags ('
    'note_id INTEGER NOT NULL REFERENCES notes(id) ON DELETE CASCADE, '
    'tag TEXT NOT NULL, '
    'PRIMARY KEY (note_id, tag))',
    'CREATE INDEX IF NOT EXISTS note_tags_tag ON note_tags(tag)',
)


def _clean_title(title: str) -> str:
    if not isinstance(title, str):
        raise TypeError('title must be a string')
    cleaned = title.strip()
    if not cleaned:
        raise ValueError('title must not be empty')
    return cleaned


def _clean_body(body: str) -> str:
    if not isinstance(body, str):
        raise TypeError('body must be a string')
    return body


def _clean_tags(tags: Iterable[str]) -> list[str]:
    cleaned: set[str] = set()
    for raw in tags:
        if not isinstance(raw, str):
            raise TypeError('tags must be strings')
        tag = raw.strip().lower()
        if _TAG_PATTERN.fullmatch(tag) is None:
            raise ValueError('invalid tag: ' + repr(raw))
        cleaned.add(tag)
    return sorted(cleaned)


def _write_tags(db: sqlite3.Connection, note_id: int, tags: list[str]) -> None:
    db.executemany(
        'INSERT INTO note_tags (note_id, tag) VALUES (?, ?)',
        [(note_id, tag) for tag in tags],
    )


def _require_note(db: sqlite3.Connection, note_id: int) -> None:
    row = db.execute('SELECT 1 FROM notes WHERE id = ?', (note_id,)).fetchone()
    if row is None:
        raise KeyError(note_id)


class NoteStore:
    """A collection of notes persisted in a SQLite database."""

    def __init__(self, path: str = ':memory:') -> None:
        self._conn: sqlite3.Connection | None = sqlite3.connect(path, check_same_thread=False)
        self._conn.execute('PRAGMA foreign_keys = ON')
        with self._conn:
            for statement in _SCHEMA:
                self._conn.execute(statement)

    def _db(self) -> sqlite3.Connection:
        if self._conn is None:
            raise RuntimeError('NoteStore is closed')
        return self._conn

    def add(self, title: str, body: str, tags: list[str]) -> int:
        clean_title = _clean_title(title)
        clean_body = _clean_body(body)
        clean_tags = _clean_tags(tags)
        db = self._db()
        with db:
            cursor = db.execute(
                'INSERT INTO notes (title, body) VALUES (?, ?)',
                (clean_title, clean_body),
            )
            note_id = int(cursor.lastrowid or 0)
            _write_tags(db, note_id, clean_tags)
        return note_id

    def get(self, note_id: int) -> dict[str, Any]:
        db = self._db()
        row = db.execute(
            'SELECT id, title, body FROM notes WHERE id = ?', (note_id,)
        ).fetchone()
        if row is None:
            raise KeyError(note_id)
        tag_rows = db.execute(
            'SELECT tag FROM note_tags WHERE note_id = ? ORDER BY tag', (note_id,)
        ).fetchall()
        return {
            'id': row[0],
            'title': row[1],
            'body': row[2],
            'tags': [tag_row[0] for tag_row in tag_rows],
        }

    def update(
        self,
        note_id: int,
        title: str | None = None,
        body: str | None = None,
        tags: list[str] | None = None,
    ) -> None:
        db = self._db()
        current = self.get(note_id)
        new_title = current['title'] if title is None else _clean_title(title)
        new_body = current['body'] if body is None else _clean_body(body)
        new_tags = current['tags'] if tags is None else _clean_tags(tags)
        with db:
            db.execute(
                'UPDATE notes SET title = ?, body = ? WHERE id = ?',
                (new_title, new_body, note_id),
            )
            if tags is not None:
                db.execute('DELETE FROM note_tags WHERE note_id = ?', (note_id,))
                _write_tags(db, note_id, new_tags)

    def delete(self, note_id: int) -> None:
        db = self._db()
        _require_note(db, note_id)
        with db:
            db.execute('DELETE FROM note_tags WHERE note_id = ?', (note_id,))
            db.execute('DELETE FROM notes WHERE id = ?', (note_id,))

    def all(self) -> list[dict[str, Any]]:
        db = self._db()
        tag_map: dict[int, list[str]] = {}
        for note_id, tag in db.execute('SELECT note_id, tag FROM note_tags ORDER BY tag').fetchall():
            tag_map.setdefault(note_id, []).append(tag)
        note_rows = db.execute('SELECT id, title, body FROM notes ORDER BY id').fetchall()
        return [
            {
                'id': note_id,
                'title': title,
                'body': body,
                'tags': tag_map.get(note_id, []),
            }
            for note_id, title, body in note_rows
        ]

    def tag_counts(self) -> dict[str, int]:
        db = self._db()
        rows = db.execute('SELECT tag, COUNT(*) FROM note_tags GROUP BY tag').fetchall()
        return {tag: int(count) for tag, count in rows}

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
