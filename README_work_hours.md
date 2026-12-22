# work_hours

A small standard-library Python module for adding up worked durations.

## Usage

```python
from work_hours import total_time

total_time(["1:30", "0:45"])  # "2:15"
total_time([])                 # "0:00"
total_time(["12:05", "12:05", "1:00"])  # "25:10"
```

## Format

- Each entry is a string of the form `H:MM`, where `H` is a non-negative integer and `MM` is a number from `00` to `59`.
- The result is a string of the form `H:MM`. Minutes are always two digits. Hours are not capped and may exceed 24.
- The order of entries does not affect the result.

## Errors

A `ValueError` is raised for entries that are not strings, do not contain exactly one colon, contain non-digit characters (including negative signs), or have minutes of 60 or more.
