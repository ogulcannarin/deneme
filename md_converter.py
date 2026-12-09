"""Convert a small Markdown subset to HTML using only the standard library.

Supported syntax: ATX headings (1-3 levels), paragraphs, unordered lists,
inline code, **strong**, *emphasis* and [text](url) links. All text is
HTML-escaped exactly once.
"""

import re
from typing import List

__all__ = ["markdown_to_html"]

_CODE_RE = re.compile(r"`([^`]*)`")
_INLINE_RE = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)|\*\*(.+?)\*\*|\*(.+?)\*")
_MAX_HEADING_LEVEL = 3
_LIST_PREFIX = "- "


def _escape_text(value: str) -> str:
    """Escape ampersand, less-than and greater-than for HTML text content."""
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _escape_attr(value: str) -> str:
    """Escape a value for use inside a double-quoted HTML attribute."""
    return _escape_text(value).replace('"', "&quot;").replace("'", "&#x27;")


def _heading_level(line: str) -> int:
    """Return the heading level (1-3) of a line, or 0 if it is not a heading.

    A heading needs 1-3 leading '#' characters followed by a space.
    """
    level = len(line) - len(line.lstrip("#"))
    if 1 <= level <= _MAX_HEADING_LEVEL and line[level:level + 1] == " ":
        return level
    return 0


def _render_inline(text: str) -> str:
    """Render inline Markdown. Code spans are protected from other conversions."""
    parts: List[str] = []
    pos = 0
    for match in _CODE_RE.finditer(text):
        parts.append(_render_emphasis(text[pos:match.start()]))
        parts.append("<code>" + _escape_text(match.group(1)) + "</code>")
        pos = match.end()
    parts.append(_render_emphasis(text[pos:]))
    return "".join(parts)


def _render_emphasis(segment: str) -> str:
    """Convert links, strong and emphasis in a segment that contains no code spans."""
    parts: List[str] = []
    pos = 0
    for match in _INLINE_RE.finditer(segment):
        parts.append(_escape_text(segment[pos:match.start()]))
        if match.group(1) is not None:
            href = _escape_attr(match.group(2))
            parts.append('<a href="' + href + '">' + _render_inline(match.group(1)) + "</a>")
        elif match.group(3) is not None:
            parts.append("<strong>" + _render_inline(match.group(3)) + "</strong>")
        else:
            parts.append("<em>" + _render_inline(match.group(4)) + "</em>")
        pos = match.end()
    parts.append(_escape_text(segment[pos:]))
    return "".join(parts)


def _flush_paragraph(blocks: List[str], lines: List[str]) -> None:
    """Emit the pending paragraph, if any, and clear the buffer."""
    if lines:
        blocks.append("<p>" + "\n".join(_render_inline(line) for line in lines) + "</p>")
        lines.clear()


def _flush_list(blocks: List[str], items: List[str]) -> None:
    """Emit the pending unordered list, if any, and clear the buffer."""
    if items:
        body = "".join("<li>" + _render_inline(item) + "</li>" for item in items)
        blocks.append("<ul>" + body + "</ul>")
        items.clear()


def markdown_to_html(text: str) -> str:
    """Convert a Markdown subset string to an HTML string.

    Args:
        text: The Markdown source. Line endings may be LF, CRLF or CR.

    Returns:
        The HTML fragment. Blocks are separated by a newline. Empty input,
        or input made only of blank lines, returns an empty string.

    Raises:
        TypeError: If ``text`` is not a str.
    """
    if not isinstance(text, str):
        raise TypeError("markdown_to_html expects a str argument")

    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    blocks: List[str] = []
    paragraph: List[str] = []
    items: List[str] = []

    for line in normalized.split("\n"):
        if line.strip() == "":
            _flush_paragraph(blocks, paragraph)
            _flush_list(blocks, items)
            continue

        level = _heading_level(line)
        if level:
            _flush_paragraph(blocks, paragraph)
            _flush_list(blocks, items)
            content = _render_inline(line[level + 1:].strip())
            blocks.append("<h" + str(level) + ">" + content + "</h" + str(level) + ">")
            continue

        if line.startswith(_LIST_PREFIX):
            _flush_paragraph(blocks, paragraph)
            items.append(line[len(_LIST_PREFIX):].strip())
            continue

        _flush_list(blocks, items)
        paragraph.append(line)

    _flush_paragraph(blocks, paragraph)
    _flush_list(blocks, items)
    return "\n".join(blocks)
