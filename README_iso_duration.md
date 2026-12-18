# iso_duration

A standard-library-only Python 3.10 module for reading, writing and humanizing ISO 8601 style durations.

## API

- `parse_duration(text: str) -> int`: converts a duration such as `P1DT2H`, `P2W` or `-PT1M30S` to signed seconds. Weeks are 7 days, a day is 86400 s, an hour is 3600 s, a minute in the time section is 60 s. Invalid input raises `ValueError`.
- `format_duration(seconds: int) -> str`: returns the canonical form, for example `90061` gives `P1DT1H1M1S`, `0` gives `PT0S`, and `-90` gives `-PT1M30S`. Weeks are never used.
- `humanize(seconds: int, parts: int = 2) -> str`: returns English text such as `1 day 2 hours`, using at most `parts` non-zero units from largest to smallest. Smaller remaining units are dropped without rounding. A negative `seconds` or `parts < 1` raises `ValueError`.

## Grammar accepted by parse_duration

- An optional single leading `-`.
- Either a week form `P<n>W` alone, or `P[<n>D][T[<n>H][<n>M][<n>S]]` with at least one component, and a `T` only when followed by a time component.
- Only uppercase letters, non-negative integers, no spaces and no fractions.
