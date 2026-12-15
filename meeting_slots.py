"""Find the earliest start minute at which every person is free for a meeting."""


def _clip_and_merge(
    busy: list[list[tuple[int, int]]], day_start: int, day_end: int
) -> list[tuple[int, int]]:
    clipped: list[tuple[int, int]] = []
    for person in busy:
        for start, end in person:
            clipped_start = max(start, day_start)
            clipped_end = min(end, day_end)
            if clipped_start < clipped_end:
                clipped.append((clipped_start, clipped_end))

    clipped.sort()
    merged: list[tuple[int, int]] = []
    for start, end in clipped:
        if merged and start <= merged[-1][1]:
            prev_start, prev_end = merged[-1]
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged


def earliest_slot(
    busy: list[list[tuple[int, int]]],
    duration: int,
    day_start: int,
    day_end: int,
) -> int | None:
    if duration < 1:
        raise ValueError('duration must be at least 1 minute')
    if day_start >= day_end:
        raise ValueError('day_start must be before day_end')

    candidate = day_start
    for busy_start, busy_end in _clip_and_merge(busy, day_start, day_end):
        if candidate + duration <= busy_start:
            return candidate
        candidate = max(candidate, busy_end)

    if candidate + duration <= day_end:
        return candidate
    return None
