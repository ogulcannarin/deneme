# interval_merge

A small standard-library Python module for merging closed integer intervals.

## API

`merge(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]`

- Overlapping intervals and intervals that touch (one's end equals another's start) are combined into one interval. For example, `(1, 2)` and `(2, 4)` become `(1, 4)`.
- Disjoint intervals such as `(1, 2)` and `(3, 4)` stay separate.
- The result is sorted by start value. The input order does not affect the result.
- An empty input returns an empty list.
- An interval whose start is greater than its end raises `ValueError`. All intervals are validated before any merging.
- The caller's list is not modified.

## Example

```python
from interval_merge import merge

merge([(1, 3), (2, 6), (7, 8)])  # [(1, 6), (7, 8)]
```
