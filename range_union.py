"""Closed integer interval merging using a sort-and-sweep approach."""


def merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Merge overlapping and touching closed intervals.

    All intervals are validated before any merging happens. The input list is
    not modified; a sorted copy is processed instead.
    """
    for start, end in intervals:
        if start > end:
            raise ValueError("invalid interval: start " + str(start) + " is greater than end " + str(end))

    ordered = sorted(intervals, key=lambda interval: interval[0])
    result: list[tuple[int, int]] = []
    for start, end in ordered:
        if result and start <= result[-1][1]:
            last_start, last_end = result[-1]
            result[-1] = (last_start, max(last_end, end))
        else:
            result.append((start, end))
    return result
