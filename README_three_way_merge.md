# Three-way line merge

This module (`three_way_merge.py`) merges two edits of the same base text, line by line.

## API

- `merge3(base, ours, theirs)` returns a `MergeResult` with:
  - `text`: the merged text. Unresolved conflicts are written with Git-style markers.
  - `conflicts`: a list of `Conflict` objects with `id` (0-based, in text order), `base`, `ours` and `theirs`. Each field holds the joined lines, each ending in a newline. A deleted side is an empty string.
- `resolve(result, choices)` returns the rebuilt text as a `str`. `choices` maps conflict ids to `'ours'` or `'theirs'`.
  - Unknown ids raise `KeyError`. Any value other than `'ours'` or `'theirs'` raises `ValueError`.
  - Choices accumulate on the same `MergeResult`. A later choice for the same id replaces the earlier one.
  - Conflict ids never change, even after other conflicts are resolved.

## Rules

- Changes made on one side only are applied automatically.
- Two changes that are identical are applied once and are not conflicts.
- Changes that touch adjacent lines without sharing a base line are merged.
- A line deleted on one side and changed on the other is a conflict.
- Conflict markers:

```
<<<<<<< ours
...ours lines...
=======
...theirs lines...
>>>>>>> theirs
```

## Example

```python
from three_way_merge import merge3, resolve

result = merge3('a\nb\nc\n', 'a\nB\nc\n', 'a\nb\nC\n')
print(result.conflicts)
print(resolve(result, {0: 'ours'}))
```
