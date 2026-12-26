'''Streaming analysis of nginx/Apache combined-format web access logs.'''

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

_QUOTED = r'\x22(?:[^\x22\\]|\\.)*\x22'
_LINE_RE = re.compile(
    r'^(?P<ip>[^ ]+) [^ ]+ [^ ]+ \[(?P<ts>[^\]]+)\] '
    + _QUOTED
    + r' (?P<status>[0-9]{3}) [^ ]+(?: '
    + _QUOTED
    + ' '
    + _QUOTED
    + r')?$'
)
_TIMESTAMP_FORMAT = '%d/%b/%Y:%H:%M:%S %z'
_SPIKE_FACTOR = 3


@dataclass(frozen=True)
class LogStats:
    total_requests: int
    error_count: int
    error_rate: float
    ip_counts: dict[str, int]
    spikes: list[tuple[int, int]]
    unreadable_lines: int


def _find_spikes(
    window_counts: dict[int, int],
    window_seconds: int,
    min_requests: int | None = None,
) -> list[tuple[int, int]]:
    '''Return windows whose count exceeds three times the average over the full time span.

    The span runs from the earliest to the latest window by timestamp. Empty windows
    inside it count as zero; they can never be spikes, so only their number is needed,
    and that number is computed arithmetically. When min_requests is given, a window
    is kept only if its count is greater than or equal to it; the average is unaffected.
    '''
    if not window_counts:
        return []
    first_start = min(window_counts)
    last_start = max(window_counts)
    total = sum(window_counts.values())
    window_number = (last_start - first_start) // window_seconds + 1
    return [
        (start, count)
        for start, count in sorted(window_counts.items())
        if count * window_number > _SPIKE_FACTOR * total
        and (min_requests is None or count >= min_requests)
    ]


def _validate_min_requests(min_requests: object) -> None:
    if min_requests is None:
        return
    if isinstance(min_requests, bool) or not isinstance(min_requests, int) or min_requests < 1:
        raise ValueError(f'min_requests must be a positive integer, got {min_requests!r}')


def analyze_log(
    path: str | Path,
    window_seconds: int = 60,
    min_requests: int | None = None,
) -> LogStats:
    '''Analyse a combined-format access log in a single streaming pass.

    window_seconds is the window size in seconds (positive integer).
    min_requests is an optional minimum request count for a reported spike window
    (inclusive, positive integer); None keeps the default behaviour.
    '''
    if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 0:
        raise ValueError(f'window_seconds must be a positive integer, got {window_seconds!r}')
    _validate_min_requests(min_requests)
    try:
        handle = open(path, 'r', encoding='utf-8', errors='replace')
    except (FileNotFoundError, IsADirectoryError) as exc:
        raise FileNotFoundError(f'no such file: {path}') from exc

    total = 0
    errors = 0
    unreadable = 0
    ip_counts: dict[str, int] = {}
    window_counts: dict[int, int] = {}
    with handle:
        for raw_line in handle:
            line = raw_line.rstrip('\r\n')
            if not line.strip():
                continue
            match = _LINE_RE.match(line)
            if match is None:
                unreadable += 1
                continue
            try:
                moment = datetime.strptime(match.group('ts'), _TIMESTAMP_FORMAT)
            except ValueError:
                unreadable += 1
                continue
            status = int(match.group('status'))
            ip = match.group('ip')
            epoch = int(moment.timestamp())
            start = epoch - epoch % window_seconds
            total += 1
            if 500 <= status <= 599:
                errors += 1
            ip_counts[ip] = ip_counts.get(ip, 0) + 1
            window_counts[start] = window_counts.get(start, 0) + 1

    error_rate = errors / total if total else 0.0
    return LogStats(
        total_requests=total,
        error_count=errors,
        error_rate=error_rate,
        ip_counts=ip_counts,
        spikes=_find_spikes(window_counts, window_seconds, min_requests),
        unreadable_lines=unreadable,
    )
