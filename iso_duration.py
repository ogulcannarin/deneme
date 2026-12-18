"""Read, write and humanize ISO 8601 style duration strings (standard library only)."""

import re

_SECONDS_PER_WEEK = 604800
_SECONDS_PER_DAY = 86400
_SECONDS_PER_HOUR = 3600
_SECONDS_PER_MINUTE = 60
_SECONDS_PER_SECOND = 1

_WEEK_PATTERN = re.compile(r"P([0-9]+)W")
_DATE_TIME_PATTERN = re.compile(
    r"P(?:([0-9]+)D)?(T(?:([0-9]+)H)?(?:([0-9]+)M)?(?:([0-9]+)S)?)?"
)

_HUMAN_UNITS = (
    (_SECONDS_PER_DAY, "day"),
    (_SECONDS_PER_HOUR, "hour"),
    (_SECONDS_PER_MINUTE, "minute"),
    (_SECONDS_PER_SECOND, "second"),
)


def _require_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError(name + " must be an int")
    return value


def parse_duration(text: str) -> int:
    """Convert an ISO 8601 duration such as 'P1DT2H' or '-PT1M30S' to signed seconds."""
    if not isinstance(text, str):
        raise ValueError("duration must be a string")

    sign = 1
    body = text
    if body.startswith("-"):
        sign = -1
        body = body[1:]

    week = _WEEK_PATTERN.fullmatch(body)
    if week is not None:
        return sign * int(week.group(1)) * _SECONDS_PER_WEEK

    match = _DATE_TIME_PATTERN.fullmatch(body)
    if match is None:
        raise ValueError("invalid ISO 8601 duration: " + repr(text))

    days, time_part, hours, minutes, seconds = match.groups()
    has_time_value = hours is not None or minutes is not None or seconds is not None

    if days is None and not has_time_value:
        raise ValueError("duration has no components: " + repr(text))
    if time_part is not None and not has_time_value:
        raise ValueError("'T' must be followed by a time component: " + repr(text))

    total = 0
    if days is not None:
        total += int(days) * _SECONDS_PER_DAY
    if hours is not None:
        total += int(hours) * _SECONDS_PER_HOUR
    if minutes is not None:
        total += int(minutes) * _SECONDS_PER_MINUTE
    if seconds is not None:
        total += int(seconds) * _SECONDS_PER_SECOND
    return sign * total


def format_duration(seconds: int) -> str:
    """Return the canonical ISO 8601 duration for an integer number of seconds."""
    value = _require_int(seconds, "seconds")
    if value == 0:
        return "PT0S"

    sign = "-" if value < 0 else ""
    remaining = abs(value)

    days, remaining = divmod(remaining, _SECONDS_PER_DAY)
    hours, remaining = divmod(remaining, _SECONDS_PER_HOUR)
    minutes, secs = divmod(remaining, _SECONDS_PER_MINUTE)

    date_part = ""
    if days:
        date_part = str(days) + "D"

    time_part = ""
    if hours:
        time_part += str(hours) + "H"
    if minutes:
        time_part += str(minutes) + "M"
    if secs:
        time_part += str(secs) + "S"

    if time_part:
        time_part = "T" + time_part

    return sign + "P" + date_part + time_part


def humanize(seconds: int, parts: int = 2) -> str:
    """Describe a non-negative number of seconds in English, using at most `parts` units."""
    value = _require_int(seconds, "seconds")
    max_parts = _require_int(parts, "parts")
    if value < 0:
        raise ValueError("seconds must be non-negative")
    if max_parts < 1:
        raise ValueError("parts must be at least 1")
    if value == 0:
        return "0 seconds"

    remaining = value
    pieces: list[str] = []
    for size, name in _HUMAN_UNITS:
        if len(pieces) >= max_parts:
            break
        count, remaining = divmod(remaining, size)
        if count:
            label = name if count == 1 else name + "s"
            pieces.append(str(count) + " " + label)
    return " ".join(pieces)
