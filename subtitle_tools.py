"""Parse, render, shift and clean SubRip (.srt) subtitle cues using only the standard library."""

import re
from dataclasses import dataclass


@dataclass
class Cue:
    start: int
    end: int
    text: str


class SubtitleError(ValueError):
    def __init__(self, message: str, block: int) -> None:
        super().__init__(message)
        self.block = block


_NUMBER_RE = re.compile(r"[0-9]+")
_TIME_RE = re.compile(
    r"([0-9]{2}):([0-9]{2}):([0-9]{2}),([0-9]{3}) --> "
    r"([0-9]{2}):([0-9]{2}):([0-9]{2}),([0-9]{3})"
)


def _timestamp_to_ms(hours: str, minutes: str, seconds: str, millis: str, block: int) -> int:
    minute_value = int(minutes)
    second_value = int(seconds)
    if minute_value > 59 or second_value > 59:
        raise SubtitleError("minutes and seconds must be at most 59 in block " + str(block), block)
    total_seconds = int(hours) * 3600 + minute_value * 60 + second_value
    return total_seconds * 1000 + int(millis)


def _parse_block(lines: list[str], block: int) -> Cue:
    if _NUMBER_RE.fullmatch(lines[0]) is None:
        raise SubtitleError("block " + str(block) + " must start with a whole number line", block)
    if len(lines) < 2:
        raise SubtitleError("block " + str(block) + " has no time line", block)
    match = _TIME_RE.fullmatch(lines[1])
    if match is None:
        raise SubtitleError("block " + str(block) + " has a malformed time line", block)
    start_parts = match.group(1, 2, 3, 4)
    end_parts = match.group(5, 6, 7, 8)
    start = _timestamp_to_ms(*start_parts, block)
    end = _timestamp_to_ms(*end_parts, block)
    if end <= start:
        raise SubtitleError("block " + str(block) + " ends before or at its start", block)
    text_lines = lines[2:]
    if not text_lines:
        raise SubtitleError("block " + str(block) + " has no text line", block)
    return Cue(start, end, "\n".join(text_lines))


def parse(text: str) -> list[Cue]:
    """Parse SubRip text into cues, raising SubtitleError with the 1-based block number on failure."""
    if text.startswith("\ufeff"):
        text = text[1:]
    text = text.replace("\r\n", "\n")
    blocks: list[list[str]] = []
    current: list[str] = []
    for line in text.split("\n"):
        if line.strip() == "":
            if current:
                blocks.append(current)
                current = []
        else:
            current.append(line)
    if current:
        blocks.append(current)
    cues: list[Cue] = []
    for index, block_lines in enumerate(blocks, start=1):
        cues.append(_parse_block(block_lines, index))
    return cues


def _format_timestamp(ms: int) -> str:
    hours = ms // 3600000
    minutes = (ms // 60000) % 60
    seconds = (ms // 1000) % 60
    millis = ms % 1000
    return f"{hours:02d}:{minutes:02d}:{seconds:02d},{millis:03d}"


def render(cues: list[Cue]) -> str:
    """Render cues as SubRip text with numbering from 1 and LF line endings."""
    if not cues:
        return ""
    blocks: list[str] = []
    for number, cue in enumerate(cues, start=1):
        time_line = _format_timestamp(cue.start) + " --> " + _format_timestamp(cue.end)
        block_lines = [str(number), time_line] + cue.text.split("\n")
        blocks.append("\n".join(block_lines))
    return "\n\n".join(blocks) + "\n"


def shift(cues: list[Cue], ms: int) -> list[Cue]:
    """Return new cues moved by ms; cues ending at or before 0 are dropped and starts are clamped to 0."""
    shifted: list[Cue] = []
    for cue in cues:
        new_end = cue.end + ms
        if new_end <= 0:
            continue
        new_start = max(0, cue.start + ms)
        shifted.append(Cue(new_start, new_end, cue.text))
    return shifted


def clean(cues: list[Cue], max_gap: int) -> list[Cue]:
    """Return new cues sorted by start with same-text neighbours merged and overlaps cut."""
    kept: list[Cue] = []
    for cue in sorted(cues, key=lambda item: item.start):
        if kept:
            previous = kept[-1]
            if previous.text == cue.text and cue.start <= previous.end + max_gap:
                kept[-1] = Cue(previous.start, max(previous.end, cue.end), previous.text)
                continue
            if previous.end > cue.start:
                if cue.start <= previous.start:
                    kept.pop()
                else:
                    kept[-1] = Cue(previous.start, cue.start, previous.text)
        kept.append(Cue(cue.start, cue.end, cue.text))
    return kept
