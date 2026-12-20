import re

_NOTE_NAMES_SHARP = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
_NOTE_NAMES_FLAT = ("C", "Db", "D", "Eb", "E", "F", "Gb", "G", "Ab", "A", "Bb", "B")
_LETTER_PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}

_CHORD_RE = re.compile(
    r"([A-G][#b]?)(maj7|add9|sus2|sus4|m7|dim|aug|m|7|6|9|)(?:/([A-G][#b]?))?"
)
_BRACKET_RE = re.compile(r"\[([^\[\]]*)\]")


def _note_pc(note: str) -> int:
    value = _LETTER_PC[note[0]]
    if len(note) == 2:
        value += 1 if note[1] == "#" else -1
    return value % 12


def _parse(chord: str) -> tuple[int, str, int | None]:
    """Parse a strict chord; return (root_pc, type, bass_pc or None)."""
    if not isinstance(chord, str):
        raise ValueError(f"invalid chord: {chord!r}")
    match = _CHORD_RE.fullmatch(chord)
    if match is None:
        raise ValueError(f"invalid chord: {chord!r}")
    root, chord_type, bass = match.group(1), match.group(2), match.group(3)
    bass_pc = None if bass is None else _note_pc(bass)
    return _note_pc(root), chord_type, bass_pc


def _render(root_pc: int, chord_type: str, bass_pc: int | None, flats: bool) -> str:
    table = _NOTE_NAMES_FLAT if flats else _NOTE_NAMES_SHARP
    text = table[root_pc % 12] + chord_type
    if bass_pc is not None:
        text += "/" + table[bass_pc % 12]
    return text


def _sheet_chords(text: str) -> list[str]:
    """Return bracketed contents that are valid chords, in order, as written."""
    found: list[str] = []
    for match in _BRACKET_RE.finditer(text):
        content = match.group(1)
        try:
            _parse(content)
        except ValueError:
            continue
        found.append(content)
    return found


def transpose_chord(chord: str, semitones: int, flats: bool = False) -> str:
    """Transpose a single chord by the given number of semitones."""
    root_pc, chord_type, bass_pc = _parse(chord)
    new_root = (root_pc + semitones) % 12
    new_bass = None if bass_pc is None else (bass_pc + semitones) % 12
    return _render(new_root, chord_type, new_bass, flats)


def transpose_sheet(text: str, semitones: int, flats: bool = False) -> str:
    """Transpose every valid bracketed chord in text; leave everything else unchanged."""

    def _replace(match: re.Match) -> str:
        content = match.group(1)
        try:
            root_pc, chord_type, bass_pc = _parse(content)
        except ValueError:
            return match.group(0)
        new_root = (root_pc + semitones) % 12
        new_bass = None if bass_pc is None else (bass_pc + semitones) % 12
        return "[" + _render(new_root, chord_type, new_bass, flats) + "]"

    return _BRACKET_RE.sub(_replace, text)


def chords_used(text: str) -> list[str]:
    """Return distinct valid bracketed chords in first-occurrence order, as written."""
    seen: set[str] = set()
    result: list[str] = []
    for chord in _sheet_chords(text):
        if chord not in seen:
            seen.add(chord)
            result.append(chord)
    return result


def capo_options(text: str, easy: list[str]) -> list[int]:
    """Return capo positions 0..11 where every chord in text has an easy shape."""
    easy_keys: set[tuple[int, str, int | None]] = set()
    for shape in easy:
        easy_keys.add(_parse(shape))

    text_chords = [_parse(chord) for chord in _sheet_chords(text)]
    if not text_chords:
        return list(range(12))

    result: list[int] = []
    for capo in range(12):
        playable = True
        for root_pc, chord_type, bass_pc in text_chords:
            shifted_bass = None if bass_pc is None else (bass_pc - capo) % 12
            key = ((root_pc - capo) % 12, chord_type, shifted_bass)
            if key not in easy_keys:
                playable = False
                break
        if playable:
            result.append(capo)
    return result
