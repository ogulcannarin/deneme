# Gradebook

A small, in-memory grade book module written in Python using only the standard library.

## Usage

```python
from gradebook import Gradebook

book = Gradebook()
book.add_grade('Ayşe', 90)
book.add_grade('Ayşe', 91)
book.average('Ayşe')  # 90.5
book.top(1)            # [('Ayşe', 90.5)]
```

## API

- `add_grade(student: str, score: int) -> None`: Adds a score in the range 0 to 100 (inclusive). Raises `ValueError` for an empty name, a non-integer score (including `bool`), or an out-of-range score. A rejected call leaves the records unchanged.
- `average(student: str) -> float`: Returns the mean of the student's scores rounded to 2 decimals. Raises `KeyError` if the student has no scores.
- `top(n: int) -> list[tuple[str, float]]`: Returns up to `n` `(name, average)` pairs sorted by average descending, then name ascending. Raises `ValueError` if `n` is less than 1. If `n` exceeds the number of students, all students are returned.

## Notes

- Rounding uses Python's built-in `round(value, 2)`.
- `top()` sorts by the rounded average that it returns.
