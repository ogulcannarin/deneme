# chord_transpose

A standard-library-only Python module for transposing guitar chords in lyric sheets.

## Functions

- `transpose_chord(chord, semitones, flats=False)` shifts the root and bass of one chord, keeps its type, and wraps around the octave for any integer shift.
- `transpose_sheet(text, semitones, flats=False)` transposes valid chords written inside square brackets and leaves all other text unchanged, including line endings.
- `chords_used(text)` lists valid chord words in first-occurrence order, without repeats based on the written text.
- `capo_options(text, easy)` returns the capo positions 0-11 at which every chord in the text can be played with the given easy shapes, compared by pitch class.

## Chord grammar

A chord is a root from A to G with an optional `#` or `b`, followed by one of the types `(empty)`, `m`, `7`, `m7`, `maj7`, `sus2`, `sus4`, `dim`, `aug`, `6`, `9`, `add9`, and an optional `/bass` written the same way as a root.

## Notes

- `flats=False` spells notes with sharps and `flats=True` spells them with flats.
- Invalid chords passed to `transpose_chord` or `capo_options` raise `ValueError`.
