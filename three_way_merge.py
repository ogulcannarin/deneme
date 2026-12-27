from dataclasses import dataclass
from difflib import SequenceMatcher
from typing import Dict, List, Mapping, Tuple, Union

__all__ = ['Conflict', 'MergeResult', 'merge3', 'resolve']

NL = chr(10)
OURS_MARKER = '<<<<<<< ours' + NL
SEPARATOR_MARKER = '=======' + NL
THEIRS_MARKER = '>>>>>>> theirs' + NL
VALID_CHOICES = ('ours', 'theirs')
OURS_SIDE = 0
THEIRS_SIDE = 1


@dataclass(frozen=True)
class Conflict:
    id: int
    base: str
    ours: str
    theirs: str


@dataclass
class _Hunk:
    start: int
    end: int
    lines: List[str]
    side: int


class MergeResult:
    def __init__(self, text: str, conflicts: List[Conflict], segments: List[Union[str, Conflict]]) -> None:
        self.text = text
        self.conflicts = conflicts
        self._segments = segments
        self._choices: Dict[int, str] = {}


def _require_str(name: str, value: object) -> None:
    if not isinstance(value, str):
        raise TypeError(f'{name} must be str, not {type(value).__name__}')


def _split_lines(text: str) -> List[str]:
    parts = text.split(NL)
    lines = [part + NL for part in parts[:-1]]
    if parts[-1]:
        lines.append(parts[-1])
    return lines


def _with_newline(text: str) -> str:
    if not text or text.endswith(NL):
        return text
    return text + NL


def _diff_hunks(base_lines: List[str], side_lines: List[str], side: int) -> List[_Hunk]:
    matcher = SequenceMatcher(None, base_lines, side_lines, autojunk=False)
    hunks: List[_Hunk] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag != 'equal':
            hunks.append(_Hunk(i1, i2, side_lines[j1:j2], side))
    return hunks


def _hunk_order(hunk: _Hunk) -> Tuple[int, int, int]:
    return (hunk.start, 0 if hunk.end > hunk.start else 1, hunk.side)


def _overlaps(first: _Hunk, second: _Hunk) -> bool:
    first_empty = first.start == first.end
    second_empty = second.start == second.end
    if first_empty and second_empty:
        return first.start == second.start
    if first_empty:
        return second.start <= first.start < second.end
    if second_empty:
        return first.start <= second.start < first.end
    return first.start < second.end and second.start < first.end


def _group_hunks(hunks: List[_Hunk]) -> List[List[_Hunk]]:
    groups: List[List[_Hunk]] = []
    for hunk in hunks:
        if groups and any(_overlaps(member, hunk) for member in groups[-1]):
            groups[-1].append(hunk)
        else:
            groups.append([hunk])
    return groups


def _render_side(base_lines: List[str], hunks: List[_Hunk], start: int, end: int) -> List[str]:
    rendered: List[str] = []
    position = start
    for hunk in sorted(hunks, key=lambda item: (item.start, item.end)):
        rendered.extend(base_lines[position:hunk.start])
        rendered.extend(hunk.lines)
        position = hunk.end
    rendered.extend(base_lines[position:end])
    return rendered


def _markers(conflict: Conflict) -> str:
    return (
        OURS_MARKER
        + _with_newline(conflict.ours)
        + SEPARATOR_MARKER
        + _with_newline(conflict.theirs)
        + THEIRS_MARKER
    )


def _compose(segments: List[Union[str, Conflict]], choices: Mapping[int, str]) -> str:
    parts: List[str] = []
    for segment in segments:
        if isinstance(segment, str):
            parts.append(segment)
            continue
        choice = choices.get(segment.id)
        if choice == 'ours':
            parts.append(segment.ours)
        elif choice == 'theirs':
            parts.append(segment.theirs)
        else:
            parts.append(_markers(segment))
    return ''.join(parts)


def merge3(base: str, ours: str, theirs: str) -> MergeResult:
    _require_str('base', base)
    _require_str('ours', ours)
    _require_str('theirs', theirs)

    base_lines = _split_lines(base)
    hunks = _diff_hunks(base_lines, _split_lines(ours), OURS_SIDE)
    hunks += _diff_hunks(base_lines, _split_lines(theirs), THEIRS_SIDE)
    hunks.sort(key=_hunk_order)

    segments: List[Union[str, Conflict]] = []
    conflicts: List[Conflict] = []
    cursor = 0
    for group in _group_hunks(hunks):
        start = min(hunk.start for hunk in group)
        end = max(hunk.end for hunk in group)
        if start > cursor:
            segments.append(''.join(base_lines[cursor:start]))
        cursor = end

        ours_hunks = [hunk for hunk in group if hunk.side == OURS_SIDE]
        theirs_hunks = [hunk for hunk in group if hunk.side == THEIRS_SIDE]
        base_region = base_lines[start:end]
        ours_region = _render_side(base_lines, ours_hunks, start, end)
        theirs_region = _render_side(base_lines, theirs_hunks, start, end)

        if ours_region == theirs_region:
            segments.append(''.join(ours_region))
        elif ours_region == base_region:
            segments.append(''.join(theirs_region))
        elif theirs_region == base_region:
            segments.append(''.join(ours_region))
        else:
            conflict = Conflict(
                id=len(conflicts),
                base=''.join(base_region),
                ours=''.join(ours_region),
                theirs=''.join(theirs_region),
            )
            conflicts.append(conflict)
            segments.append(conflict)

    if cursor < len(base_lines):
        segments.append(''.join(base_lines[cursor:]))

    text = _compose(segments, {})
    return MergeResult(text, conflicts, segments)


def resolve(result: MergeResult, choices: Mapping[int, str]) -> str:
    if not isinstance(result, MergeResult):
        raise TypeError(f'result must be MergeResult, not {type(result).__name__}')
    valid_ids = {conflict.id for conflict in result.conflicts}
    pending: Dict[int, str] = {}
    for key, value in choices.items():
        if key not in valid_ids:
            raise KeyError(key)
        if value not in VALID_CHOICES:
            raise ValueError(f'choice must be one of {", ".join(VALID_CHOICES)}, got {value!r}')
        pending[key] = value
    result._choices.update(pending)
    return _compose(result._segments, result._choices)
