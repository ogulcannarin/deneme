"""Minimum-raggedness paragraph line breaking using dynamic programming."""

from typing import Iterable, List, Sequence, Tuple


def _check_width(width: object) -> int:
    if isinstance(width, bool) or not isinstance(width, int) or width < 1:
        raise ValueError("width must be an integer >= 1")
    return width


def _check_words(words: Sequence[str], width: int) -> List[str]:
    checked: List[str] = []
    for word in words:
        if not isinstance(word, str):
            raise TypeError("every word must be a str")
        if word == "":
            raise ValueError("words must be non-empty")
        if any(ch.isspace() for ch in word):
            raise ValueError("words must not contain whitespace")
        if len(word) > width:
            raise ValueError("word is longer than width: " + repr(word))
        checked.append(word)
    return checked


def _plan(words: List[str], width: int) -> List[Tuple[int, int]]:
    """Return (start, end) spans of the optimal lines, end exclusive."""
    n = len(words)
    if n == 0:
        return []

    cost = [0] * (n + 1)
    line_count = [0] * (n + 1)
    choice = [0] * (n + 1)

    for i in range(n - 1, -1, -1):
        best_key: Tuple[int, int, int] = (0, 0, 0)
        best_end = i + 1
        found = False
        line_len = 0
        for j in range(i, n):
            word_len = len(words[j])
            line_len = line_len + 1 + word_len if j > i else word_len
            if line_len > width:
                break
            end = j + 1
            if end == n:
                line_cost = 0
            else:
                line_cost = (width - line_len) ** 2
            key = (line_cost + cost[end], 1 + line_count[end], -(end - i))
            if not found or key < best_key:
                best_key = key
                best_end = end
                found = True
        cost[i] = best_key[0]
        line_count[i] = best_key[1]
        choice[i] = best_end

    spans: List[Tuple[int, int]] = []
    start = 0
    while start < n:
        end = choice[start]
        spans.append((start, end))
        start = end
    return spans


def break_lines(words: Sequence[str], width: int) -> List[str]:
    """Split words into lines of at most width characters with minimum raggedness."""
    checked_width = _check_width(width)
    checked = _check_words(words, checked_width)
    spans = _plan(checked, checked_width)
    return [" ".join(checked[s:e]) for s, e in spans]


def raggedness(lines: Iterable[str], width: int) -> int:
    """Total cost of all lines except the last one."""
    line_list = list(lines)
    total = 0
    for line in line_list[:-1]:
        total += (width - len(line)) ** 2
    return total


def justify(words: Sequence[str], width: int) -> List[str]:
    """Break words as break_lines does, then pad non-last multi-word lines to width."""
    checked_width = _check_width(width)
    checked = _check_words(words, checked_width)
    spans = _plan(checked, checked_width)
    result: List[str] = []
    last_index = len(spans) - 1
    for index, (s, e) in enumerate(spans):
        group = checked[s:e]
        if index == last_index or len(group) == 1:
            result.append(" ".join(group))
            continue
        gaps = len(group) - 1
        text_len = sum(len(w) for w in group)
        spaces = checked_width - text_len
        base, extra = divmod(spaces, gaps)
        parts: List[str] = []
        for k, word in enumerate(group[:-1]):
            parts.append(word)
            parts.append(" " * (base + (1 if k < extra else 0)))
        parts.append(group[-1])
        result.append("".join(parts))
    return result
