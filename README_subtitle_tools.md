# subtitle_tools

Standard-library Python module for SubRip (.srt) subtitles.

## Functions

- `parse(text)` reads SubRip text into a list of `Cue` objects. It ignores a leading byte order mark, accepts LF or CRLF line endings, and raises `SubtitleError` with the 1-based block number of a malformed block.
- `render(cues)` writes cues as SubRip text, numbered from 1, with LF line endings, one blank line between blocks and a single trailing newline.
- `shift(cues, ms)` returns new cues moved by `ms` milliseconds. Cues that end at or before 0 are dropped and negative starts are clamped to 0.
- `clean(cues, max_gap)` returns new cues sorted by start. Neighbouring cues with the same text are merged when the gap is at most `max_gap` milliseconds, and overlapping cues with different text have the earlier cue cut back to the later start.

## Data types

- `Cue(start, end, text)` holds times in milliseconds and text with lines joined by `\n`.
- `SubtitleError(ValueError)` has a `block` attribute with the 1-based block position.

All functions return new objects and leave their inputs unchanged.
