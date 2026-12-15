"""Convert integers in the range 1-3999 to canonical uppercase Roman numerals and back."""

_ROMAN_TABLE: tuple[tuple[int, str], ...] = (
    (1000, "M"),
    (900, "CM"),
    (500, "D"),
    (400, "CD"),
    (100, "C"),
    (90, "XC"),
    (50, "L"),
    (40, "XL"),
    (10, "X"),
    (9, "IX"),
    (5, "V"),
    (4, "IV"),
    (1, "I"),
)

MIN_VALUE: int = 1
MAX_VALUE: int = 3999


def to_roman(n: int) -> str:
    """Return the canonical Roman numeral for n, where 1 <= n <= 3999."""
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError(f"expected an int, got {type(n).__name__}")
    if n < MIN_VALUE or n > MAX_VALUE:
        raise ValueError(f"value {n} is outside the range {MIN_VALUE}-{MAX_VALUE}")

    parts: list[str] = []
    remaining = n
    for value, symbol in _ROMAN_TABLE:
        count, remaining = divmod(remaining, value)
        parts.append(symbol * count)
    return "".join(parts)


def from_roman(s: str) -> int:
    """Parse a canonical uppercase Roman numeral and return its integer value.

    Raises ValueError for empty input, unknown characters, lowercase input,
    or any string that is not the canonical form of its value.
    """
    if not isinstance(s, str):
        raise ValueError(f"expected a str, got {type(s).__name__}")
    if not s:
        raise ValueError("empty string is not a Roman numeral")

    total = 0
    index = 0
    length = len(s)
    while index < length:
        for value, symbol in _ROMAN_TABLE:
            if s.startswith(symbol, index):
                total += value
                index += len(symbol)
                break
        else:
            raise ValueError(f"invalid Roman numeral: {s!r}")

    if total > MAX_VALUE:
        raise ValueError(f"value {total} exceeds the maximum {MAX_VALUE}")
    if to_roman(total) != s:
        raise ValueError(f"non-canonical Roman numeral: {s!r}")
    return total
