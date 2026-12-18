# line_diff

A small, standard-library-only line diff tool.

## API

- `diff(a, b)` returns a list of `(op, line)` tuples. `op` is `"="` for a shared line, `"-"` for a line only in `a`, and `"+"` for a line only in `b`. The result is a minimal edit script based on the longest common subsequence. Within each change block, deletions come before insertions.
- `apply(a, ops)` applies an edit script to `a` and returns a new list. It raises `ValueError` if the script does not match `a` or does not consume all of its lines. `a` is not modified.
- `stats(ops)` returns `{"added": int, "removed": int, "unchanged": int}`.

## Example

```python
from line_diff import apply, diff, stats

ops = diff(["x", "y", "z"], ["x", "q", "z"])
# [("=", "x"), ("-", "y"), ("+", "q"), ("=", "z")]
assert apply(["x", "y", "z"], ops) == ["x", "q", "z"]
assert stats(ops) == {"added": 1, "removed": 1, "unchanged": 2}
```

## Complexity

The diff uses an O(n·m) dynamic programming table, which is suitable for inputs of a few hundred lines.
