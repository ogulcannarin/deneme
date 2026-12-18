"""Line-based diff utility: compute, apply and summarize line edit scripts."""

from typing import Any

_VALID_KINDS = ("=", "-", "+")


def _as_lines(value: Any, name: str) -> list[str]:
    if not isinstance(value, (list, tuple)):
        raise TypeError(name + " must be a list of strings")
    result: list[str] = []
    for item in value:
        if not isinstance(item, str):
            raise TypeError(name + " must contain only strings")
        result.append(item)
    return result


def _checked_ops(ops: Any) -> list[tuple[str, str]]:
    if not isinstance(ops, (list, tuple)):
        raise ValueError("ops must be a list of (kind, line) tuples")
    checked: list[tuple[str, str]] = []
    for item in ops:
        if not isinstance(item, (tuple, list)) or len(item) != 2:
            raise ValueError("each operation must be a (kind, line) pair")
        kind, line = item[0], item[1]
        if not isinstance(kind, str) or kind not in _VALID_KINDS:
            raise ValueError("unknown operation type: " + repr(kind))
        if not isinstance(line, str):
            raise ValueError("operation line must be a string")
        checked.append((kind, line))
    return checked


def _matched_pairs(a: list[str], b: list[str]) -> list[tuple[int, int]]:
    """Return index pairs (i, j) of one longest common subsequence of a and b."""
    n = len(a)
    m = len(b)
    # table[i][j] is the LCS length of a[i:] and b[j:].
    table = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        row = table[i]
        next_row = table[i + 1]
        a_line = a[i]
        for j in range(m - 1, -1, -1):
            if a_line == b[j]:
                row[j] = next_row[j + 1] + 1
            else:
                row[j] = max(next_row[j], row[j + 1])

    pairs: list[tuple[int, int]] = []
    i = 0
    j = 0
    while i < n and j < m:
        if a[i] == b[j]:
            pairs.append((i, j))
            i += 1
            j += 1
        elif table[i + 1][j] >= table[i][j + 1]:
            i += 1
        else:
            j += 1
    return pairs


def diff(a: list[str], b: list[str]) -> list[tuple[str, str]]:
    """Return a minimal edit script turning a into b.

    Each change block lists all deletions before all insertions.
    """
    left = _as_lines(a, "a")
    right = _as_lines(b, "b")
    pairs = _matched_pairs(left, right)
    # Sentinel at the end flushes the trailing change block.
    pairs.append((len(left), len(right)))

    ops: list[tuple[str, str]] = []
    prev_i = 0
    prev_j = 0
    for index, (i, j) in enumerate(pairs):
        ops.extend(("-", line) for line in left[prev_i:i])
        ops.extend(("+", line) for line in right[prev_j:j])
        if index < len(pairs) - 1:
            ops.append(("=", left[i]))
            prev_i = i + 1
            prev_j = j + 1
        else:
            prev_i = i
            prev_j = j
    return ops


def apply(a: list[str], ops: list[tuple[str, str]]) -> list[str]:
    """Apply an edit script to a and return the new list; a is not modified."""
    lines = _as_lines(a, "a")
    checked = _checked_ops(ops)
    result: list[str] = []
    cursor = 0
    for kind, line in checked:
        if kind == "+":
            result.append(line)
            continue
        if cursor >= len(lines):
            raise ValueError("operation " + repr(kind) + " has no remaining line in a")
        if lines[cursor] != line:
            raise ValueError("operation " + repr(kind) + " does not match line in a at index " + str(cursor))
        cursor += 1
        if kind == "=":
            result.append(line)
    if cursor != len(lines):
        raise ValueError("operations did not consume all lines of a")
    return result


def stats(ops: list[tuple[str, str]]) -> dict[str, int]:
    """Count added, removed and unchanged lines in an edit script."""
    counts = {"added": 0, "removed": 0, "unchanged": 0}
    for kind, _line in _checked_ops(ops):
        if kind == "+":
            counts["added"] += 1
        elif kind == "-":
            counts["removed"] += 1
        else:
            counts["unchanged"] += 1
    return counts
