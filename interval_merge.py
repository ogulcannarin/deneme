"""Closed integer interval merging using only the standard library."""


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _validate(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    validated: list[tuple[int, int]] = []
    for item in intervals:
        if not isinstance(item, tuple) or len(item) != 2:
            raise TypeError(f"interval must be a (start, end) tuple, got {item!r}")
        start, end = item
        if not _is_int(start) or not _is_int(end):
            raise TypeError(f"interval bounds must be integers, got {item!r}")
        if start > end:
            raise ValueError(f"interval start must not exceed end, got {item!r}")
        validated.append((start, end))
    return validated


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping and touching closed intervals.

    Intervals that share only a boundary point (end == next start) are merged.
    The input list is not modified. The result is sorted by start.
    """
    validated = _validate(intervals)
    ordered = sorted(validated, key=lambda interval: interval[0])

    result: list[tuple[int, int]] = []
    for start, end in ordered:
        if result and start <= result[-1][1]:
            current_start, current_end = result[-1]
            result[-1] = (current_start, max(current_end, end))
        else:
            result.append((start, end))
    return result
