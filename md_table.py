"""Parse and render aligned Markdown pipe tables using only the standard library."""

import re

_SEPARATOR_RE = re.compile(r":?-+:?")


def _split_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    cells: list[str] = []
    buf: list[str] = []
    ends_with_separator = False
    i = 0
    n = len(s)
    while i < n:
        ch = s[i]
        if ch == "\\" and i + 1 < n and s[i + 1] == "|":
            buf.append("|")
            ends_with_separator = False
            i += 2
            continue
        if ch == "|":
            cells.append("".join(buf).strip())
            buf = []
            ends_with_separator = True
        else:
            buf.append(ch)
            ends_with_separator = False
        i += 1
    if not ends_with_separator:
        cells.append("".join(buf).strip())
    return cells


def _alignment(cell: str) -> str:
    if not _SEPARATOR_RE.fullmatch(cell):
        raise ValueError(f"invalid separator cell: {cell!r}")
    starts = cell.startswith(":")
    ends = cell.endswith(":")
    if starts and ends:
        return "center"
    if starts:
        return "left"
    if ends:
        return "right"
    return "none"


def parse(text: str) -> tuple[list[str], list[str], list[list[str]]]:
    """Return (headers, alignments, rows) for a Markdown pipe table."""
    lines = [ln[:-1] if ln.endswith("\r") else ln for ln in text.split("\n")]
    start = 0
    end = len(lines)
    while start < end and lines[start] == "":
        start += 1
    while end > start and lines[end - 1] == "":
        end -= 1
    lines = lines[start:end]

    if len(lines) < 2:
        raise ValueError("table needs at least a header line and a separator line")

    headers = _split_row(lines[0])
    sep_cells = _split_row(lines[1])
    if len(sep_cells) != len(headers):
        raise ValueError(
            f"separator has {len(sep_cells)} cells but header has {len(headers)}"
        )
    aligns = [_alignment(cell) for cell in sep_cells]

    width = len(headers)
    rows: list[list[str]] = []
    for line in lines[2:]:
        cells = _split_row(line)
        if len(cells) > width:
            raise ValueError(
                f"row has {len(cells)} cells but header has {width}"
            )
        cells.extend([""] * (width - len(cells)))
        rows.append(cells)
    return headers, aligns, rows


def _escape(cell: str) -> str:
    return cell.replace("|", "\\|")


def _pad(text: str, width: int, align: str) -> str:
    gap = width - len(text)
    if align == "right":
        return " " * gap + text
    if align == "center":
        left = gap // 2
        return " " * left + text + " " * (gap - left)
    return text + " " * gap


def _separator(width: int, align: str) -> str:
    if align == "right":
        return "-" * (width - 1) + ":"
    if align == "center":
        return ":" + "-" * (width - 2) + ":"
    if align == "left":
        return ":" + "-" * (width - 1)
    return "-" * width


def _line(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def render(headers: list[str], aligns: list[str], rows: list[list[str]]) -> str:
    """Render a header, alignments and rows as an aligned Markdown table."""
    ncols = len(headers)
    head = [_escape(h) for h in headers]
    body: list[list[str]] = []
    for row in rows:
        cells = [_escape(c) for c in row[:ncols]]
        cells.extend([""] * (ncols - len(cells)))
        body.append(cells)

    widths: list[int] = []
    for col in range(ncols):
        widths.append(max([3, len(head[col])] + [len(r[col]) for r in body]))

    out: list[str] = []
    out.append(_line([_pad(head[c], widths[c], aligns[c]) for c in range(ncols)]))
    out.append(_line([_separator(widths[c], aligns[c]) for c in range(ncols)]))
    for r in body:
        out.append(_line([_pad(r[c], widths[c], aligns[c]) for c in range(ncols)]))
    return "\n".join(out)


def tidy(text: str) -> str:
    """Parse a Markdown table and return it re-rendered with aligned columns."""
    return render(*parse(text))
