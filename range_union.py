"""Closed integer interval merging using a sort-and-sweep approach."""

__all__ = ["merge", "total_length"]


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping and touching closed intervals.

    All intervals are validated before any merging happens. The input list is
    not modified; a sorted copy is processed instead.
    """
    for start, end in intervals:
        if start > end:
            raise ValueError("invalid interval: start " + str(start) + " is greater than end " + str(end))

    intervals.sort(key=lambda interval: interval[0])
    ordered = intervals
    result: list[tuple[int, int]] = []
    for start, end in ordered:
        if result and start <= result[-1][1]:
            last_start, last_end = result[-1]
            result[-1] = (last_start, max(last_end, end))
        else:
            result.append((start, end))
    return result


def total_length(intervals: list[tuple[int, int]]) -> int:
    """Return the total length of the union of the given closed intervals.

    Every interval is validated against the raw input first, so an invalid
    interval raises ValueError wherever it appears in the list. The intervals
    are then merged with merge, and the lengths (end - start) of the merged
    intervals are summed. An empty input yields 0.
    """
    for start, end in intervals:
        if start > end:
            raise ValueError("invalid interval: start " + str(start) + " is greater than end " + str(end))

    merged = merge(intervals)
    return sum(end - start for start, end in merged)
