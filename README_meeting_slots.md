# meeting_slots

A standard-library Python module that finds the earliest common free slot for a meeting.

## API

`earliest_slot(busy, duration, day_start, day_end) -> int | None`

- `busy`: one list of `(start, end)` minute pairs per person. Intervals are half-open `[start, end)`, may be unsorted, and may overlap.
- `duration`: meeting length in minutes. Must be at least 1.
- `day_start`, `day_end`: the day window in minutes. Must satisfy `day_start < day_end`.
- Returns the earliest start minute `s` with `day_start <= s` and `s + duration <= day_end` such that no person is busy during `[s, s + duration)`, or `None` if no such start exists.

## Errors

- `ValueError` if `duration < 1` or `day_start >= day_end`.

## Method

1. Clip each busy interval to the day window and drop empty results.
2. Sort and merge the clipped intervals into a union of busy blocks.
3. Sweep the free gaps from `day_start` and return the first start that fits before the next busy block and before `day_end`.

The module has no dependencies beyond the Python standard library.