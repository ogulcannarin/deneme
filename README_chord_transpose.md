# chord_transpose

Standard-library-only Python module for transposing chord sheets.

## Chord grammar

- Root: `A`-`G` with an optional `#` or `b`.
- Type: one of the empty string, `m`, `7`, `m7`, `maj7`, `sus2`, `sus4`, `dim`, `aug`, `6`, `9`, `add9`.
- Optional bass: `/` followed by a note written like a root.

## Functions

- `transpose_chord(chord, semitones, flats=False)` shifts root and bass, keeps the type, and re-spells notes with the sharp or flat table.
- `transpose_sheet(text, semitones, flats=False)` transposes valid bracketed chords and leaves all other text unchanged.
- `chords_used(text)` lists distinct valid bracketed chords in order of first appearance, as written.
- `capo_options(text, easy)` returns the capo positions 0-11 at which every chord in the text can be played as one of the easy shapes (shifted down by the capo value, compared by pitch, type and bass).

Invalid chords raise `ValueError`.