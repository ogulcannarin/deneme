"""A small search language over NoteStore data."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from note_store import NoteStore

_TAG_PREFIX = 'tag:'


def _tokenize(text: str) -> list[tuple[str, bool]]:
    """Split text into (raw_value, is_phrase) pairs."""
    terms: list[tuple[str, bool]] = []
    pos = 0
    length = len(text)
    while pos < length:
        if text[pos].isspace():
            pos += 1
            continue
        if text[pos] == '"':
            end = text.find('"', pos + 1)
            if end == -1:
                raise ValueError('unterminated quote in query')
            terms.append((text[pos + 1:end], True))
            pos = end + 1
            continue
        start = pos
        while pos < length and not text[pos].isspace():
            pos += 1
        terms.append((text[start:pos], False))
    return terms


def parse_query(text: str) -> dict[str, list[str]]:
    """Parse a query into required/excluded tags and words, keeping order."""
    result: dict[str, list[str]] = {
        'tags': [],
        'not_tags': [],
        'words': [],
        'not_words': [],
    }
    for raw, is_phrase in _tokenize(text):
        if is_phrase:
            result['words'].append(raw.lower())
            continue
        if raw.startswith('-') and len(raw) > 1:
            body = raw[1:]
            if body.lower().startswith(_TAG_PREFIX):
                result['not_tags'].append(body[len(_TAG_PREFIX):].lower())
            else:
                result['not_words'].append(body.lower())
        elif raw.lower().startswith(_TAG_PREFIX):
            result['tags'].append(raw[len(_TAG_PREFIX):].lower())
        else:
            result['words'].append(raw.lower())
    return result


def search(store: NoteStore, query: str) -> list[int]:
    """Return ascending ids of notes matching every term of the query."""
    parsed = parse_query(query)
    required_tags = set(parsed['tags'])
    excluded_tags = set(parsed['not_tags'])
    words = parsed['words']
    excluded_words = parsed['not_words']

    matches: list[int] = []
    for note in store.all():
        note_tags = set(note['tags'])
        if not required_tags <= note_tags:
            continue
        if excluded_tags & note_tags:
            continue
        title = note['title'].lower()
        body = note['body'].lower()
        if any(word not in title and word not in body for word in words):
            continue
        if any(word in title or word in body for word in excluded_words):
            continue
        matches.append(note['id'])
    return sorted(matches)
