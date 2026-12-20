"""Chord transposition, validation and capo helpers for lyric sheets."""

import re
from typing import Iterable, NamedTuple, Optional

NOTE_NAMES_SHARP: tuple[str, ...] = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
NOTE_NAMES_FLAT: tuple[str, ...] = ("C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")

LETTER_PITCH: dict[str, int] = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
ACCIDENTAL_OFFSET: dict[str, int] = {"": 0, "#": 1, "b": -1}

CHORD_BODY = r"([A-G])([#b]?)(m|maj7|m7|7|sus2|sus4|dim|aug|6|9|add9|)(?:/([A-G])([#b]?))?"
CHORD_RE = re.compile(CHORD_BODY)
BARE_CHORD_RE = re.compile(r"(?<![A-Za-z0-9#/])" + CHORD_BODY + r"(?![A-Za-z0-9#/])")
BRACKET_RE = re.compile(r"\[([^\[\]\r\n]*)\]")


class _Chord(NamedTuple):
    root: int
    ctype: str
    bass: Optional[int]


def _pitch(letter: str, accidental: str) -> int:
    return (LETTER_PITCH[letter] + ACCIDENTAL_OFFSET[accidental]) % 12


def _spell(pitch: int, flats: bool) -> str:
    table = NOTE_NAMES_FLAT if flats else NOTE_NAMES_SHARP
    return table[pitch % 12]


def _from_match(match: "re.Match[str]") -> _Chord:
    root = _pitch(match.group(1), match.group(2) or "")
    ctype = match.group(3) or ""
    bass_letter = match.group(4)
    bass: Optional[int] = None
    if bass_letter:
        bass = _pitch(bass_letter, match.group(5) or "")
    return _Chord(root, ctype, bass)


def _parse_full(text: str) -> Optional[_Chord]:
    match = CHORD_RE.fullmatch(text)
    if match is None:
        return None
    return _from_match(match)


def _require(chord: str) -> _Chord:
    if not isinstance(chord, str):
        raise ValueError(f"invalid chord: {chord!r}")
    parsed = _parse_full(chord)
    if parsed is None:
        raise ValueError(f"invalid chord: {chord!r}")
    return parsed


def _check_semitones(semitones: int) -> None:
    if isinstance(semitones, bool) or not isinstance(semitones, int):
        raise TypeError("semitones must be an int")


def _format(chord: _Chord, shift: int, flats: bool) -> str:
    text = _spell(chord.root + shift, flats) + chord.ctype
    if chord.bass is not None:
        text += "/" + _spell(chord.bass + shift, flats)
    return text


def _shift_chord(chord: _Chord, shift: int) -> _Chord:
    bass = None if chord.bass is None else (chord.bass + shift) % 12
    return _Chord((chord.root + shift) % 12, chord.ctype, bass)


def transpose_chord(chord: str, semitones: int, flats: bool = False) -> str:
    """Shift the root and bass of a chord by semitones, keeping its type."""
    _check_semitones(semitones)
    parsed = _require(chord)
    return _format(parsed, semitones, flats)


def transpose_sheet(text: str, semitones: int, flats: bool = False) -> str:
    """Transpose valid chords written inside single-line square brackets."""
    _check_semitones(semitones)
    if not isinstance(text, str):
        raise TypeError("text must be a str")

    def replace(match: "re.Match[str]") -> str:
        parsed = _parse_full(match.group(1))
        if parsed is None:
            return match.group(0)
        return "[" + _format(parsed, semitones, flats) + "]"

    return BRACKET_RE.sub(replace, text)


def chords_used(text: str) -> list[str]:
    """Return valid chord words as written, in first-occurrence order, without repeats."""
    seen: set[str] = set()
    result: list[str] = []
    for match in BARE_CHORD_RE.finditer(text):
        word = match.group(0)
        if word not in seen:
            seen.add(word)
            result.append(word)
    return result


def capo_options(text: str, easy: Iterable[str]) -> list[int]:
    """Return capo positions 0-11 where every chord in text has an easy shape."""
    if isinstance(easy, str):
        raise ValueError("easy must be a list of chord names, not a string")
    easy_shapes: set[_Chord] = set()
    for name in easy:
        easy_shapes.add(_require(name))

    chords = [_from_match(match) for match in BARE_CHORD_RE.finditer(text)]
    result: list[int] = []
    for capo in range(12):
        if all(_shift_chord(chord, -capo) in easy_shapes for chord in chords):
            result.append(capo)
    return result
