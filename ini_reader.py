"""Standard-library reader for INI-like configuration text."""

from __future__ import annotations

import re
from dataclasses import dataclass

__all__ = ["IniError", "get_typed", "parse_ini"]

_REFERENCE_RE = re.compile(r"\$\{([^{}]*)\}")
_BACKSLASH = "\\"
_QUOTE = '"'
_TRUE_WORDS = frozenset({"true", "yes", "on", "1"})
_FALSE_WORDS = frozenset({"false", "no", "off", "0"})


class IniError(ValueError):
    """Raised for malformed INI text; ``line`` is the 1-based line number."""

    def __init__(self, message: str, line: int) -> None:
        super().__init__(f"line {line}: {message}")
        self.message = message
        self.line = line


@dataclass(frozen=True)
class _Entry:
    value: str
    line: int


def _unquote(value: str, line: int) -> str:
    """Strip enclosing double quotes and resolve \" and \\ escapes.

    Values that do not start with a quote are returned unchanged. A quoted
    value whose closing quote is not the final character is kept raw.
    """
    if not value.startswith(_QUOTE):
        return value
    chars: list[str] = []
    index = 1
    last = len(value) - 1
    while index < len(value):
        char = value[index]
        if (
            char == _BACKSLASH
            and index + 1 < len(value)
            and value[index + 1] in (_QUOTE, _BACKSLASH)
        ):
            chars.append(value[index + 1])
            index += 2
            continue
        if char == _QUOTE:
            if index == last:
                return "".join(chars)
            return value
        chars.append(char)
        index += 1
    raise IniError("unterminated quoted value", line)


def _locate(
    reference: str,
    section: str,
    line: int,
    raw: dict[str, dict[str, _Entry]],
) -> tuple[str, str]:
    """Return the (section, key) a reference points to, or raise IniError."""
    text = reference.strip()
    if "." in text:
        target_section, _, target_key = text.partition(".")
    else:
        target_section, target_key = section, text
    target_section = target_section.strip()
    target_key = target_key.strip().lower()
    if target_section not in raw:
        raise IniError(f"reference to unknown section '{target_section}'", line)
    if target_key not in raw[target_section]:
        raise IniError(
            f"reference to unknown key '{target_section}.{target_key}'", line
        )
    return target_section, target_key


def parse_ini(text: str) -> dict[str, dict[str, str]]:
    """Parse INI-like text into a mapping of section name to key/value dict."""
    raw: dict[str, dict[str, _Entry]] = {}
    current: str | None = None

    for line_no, source in enumerate(text.splitlines(), start=1):
        line = source.strip()
        if not line or line[0] in ";#":
            continue

        if line.startswith("[") and line.endswith("]"):
            name = line[1:-1].strip()
            if not name:
                raise IniError("empty section name", line_no)
            if name in raw:
                raise IniError(f"duplicate section '{name}'", line_no)
            raw[name] = {}
            current = name
            continue

        if "=" not in line:
            raise IniError("expected 'key = value' or '[section]'", line_no)
        key_part, value_part = line.split("=", 1)
        key = key_part.strip().lower()
        if not key:
            raise IniError("empty key", line_no)
        if current is None:
            raise IniError("key appears before any section", line_no)
        section_entries = raw[current]
        if key in section_entries:
            raise IniError(f"duplicate key '{key}' in section '{current}'", line_no)
        value = _unquote(value_part.strip(), line_no)
        section_entries[key] = _Entry(value, line_no)

    resolved: dict[tuple[str, str], str] = {}
    visiting: set[tuple[str, str]] = set()

    def expand(template: str, section: str, line: int) -> str:
        def repl(match: re.Match[str]) -> str:
            target_section, target_key = _locate(match.group(1), section, line, raw)
            return resolve(target_section, target_key, line)

        return _REFERENCE_RE.sub(repl, template)

    def resolve(section: str, key: str, from_line: int) -> str:
        ident = (section, key)
        if ident in resolved:
            return resolved[ident]
        if ident in visiting:
            raise IniError(
                f"circular reference to '{section}.{key}'", from_line
            )
        entry = raw[section][key]
        visiting.add(ident)
        value = expand(entry.value, section, entry.line)
        visiting.discard(ident)
        resolved[ident] = value
        return value

    result: dict[str, dict[str, str]] = {}
    for section_name, entries in raw.items():
        result[section_name] = {
            key: resolve(section_name, key, entry.line)
            for key, entry in entries.items()
        }
    return result


def get_typed(
    config: dict[str, dict[str, str]],
    section: str,
    key: str,
    kind: str,
) -> int | bool | list[str]:
    """Return the value of ``section``/``key`` converted to ``kind``.

    ``kind`` is one of ``int``, ``bool`` or ``list``. Missing section or key
    raises KeyError; conversion failures and unknown kinds raise ValueError.
    """
    if section not in config:
        raise KeyError(section)
    values = config[section]
    lookup = key if key in values else key.lower()
    if lookup not in values:
        raise KeyError(key)
    raw_value = values[lookup]

    if kind == "int":
        try:
            return int(raw_value.strip())
        except ValueError:
            raise ValueError(f"not an integer: {raw_value!r}") from None

    if kind == "bool":
        word = raw_value.strip().lower()
        if word in _TRUE_WORDS:
            return True
        if word in _FALSE_WORDS:
            return False
        raise ValueError(f"not a boolean: {raw_value!r}")

    if kind == "list":
        return [item.strip() for item in raw_value.split(",") if item.strip()]

    raise ValueError(f"unknown kind: {kind!r}")
