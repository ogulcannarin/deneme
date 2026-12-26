"""Streaming analysis of nginx/Apache combined-format web access logs."""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

_LINE_RE = re.compile(
    r'^(?P<ip>[^ ]+) [^ ]+ [^ ]+ [[](?P<ts>[^]]+)[]] "(?P<request>[^"]*)" (?P<status>[0-9]{3}) [^ ]+(?: "[^"]*" "[^"]*")?$'
)
_TIMESTAMP_FORMAT = "%d/%b/%Y:%H:%M:%S %z"
_SPIKE_FACTOR = 3


@dataclass(frozen=True)
class LogStats:
    total_requests: int
    error_count: int
    error_rate: float
    ip_counts: dict[str, int]
    spikes: list[tuple[int, int]]


def _find_spikes(window_counts: dict[int, int]) -> list[tuple[int, int]]:
    if not window_counts:
        return []
    window_total = sum(window_counts.values())
    window_number = len(window_counts)
    return [
        (start, count)
        for start, count in sorted(window_counts.items())
        if count * window_number > _SPIKE_FACTOR * window_total
    ]


def analyze_log(path: str | Path, window_seconds: int = 60) -> LogStats:
    """Analyse a combined-format access log in a single streaming pass."""
    if isinstance(window_seconds, bool) or not isinstance(window_seconds, int) or window_seconds <= 0:
        raise ValueError(f"window_seconds must be a positive integer, got {window_seconds!r}")
    try:
        handle = open(path, "r", encoding="utf-8", errors="replace")
    except (FileNotFoundError, IsADirectoryError) as exc:
        raise FileNotFoundError(f"no such file: {path}") from exc

    total = 0
    errors = 0
    ip_counts: dict[str, int] = {}
    window_counts: dict[int, int] = {}
    with handle:
        for raw_line in handle:
            match = _LINE_RE.match(raw_line.rstrip("\r\n"))
            if match is None:
                continue
            try:
                moment = datetime.strptime(match.group("ts"), _TIMESTAMP_FORMAT)
            except ValueError:
                continue
            status = int(match.group("status"))
            ip = match.group("ip")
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
        spikes=_find_spikes(window_counts),
    )
