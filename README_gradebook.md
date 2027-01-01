# Gradebook

A small in-memory gradebook for recording integer scores (0 to 100) per student.

## API

- `Gradebook()` creates an empty gradebook.
- `add_grade(student, score)` records a score. It raises `ValueError` for an empty or non-string student name, for a score that is not an integer (booleans included), or for a score outside 0 to 100.
- `average(student)` returns the mean of the student's scores, rounded to 2 decimals. It raises `KeyError` if the student has no grades.
- `letter_grade(student)` returns a letter grade derived from `average(student)`: `'A'` for 90 and above, `'B'` for 80 to 89.99, `'C'` for 70 to 79.99, `'D'` for 60 to 69.99, and `'F'` below 60. Boundaries are inclusive at their lower value. It raises `KeyError` for a student with no grades and does not change any stored data.
- `top(n)` returns up to `n` `(student, average)` pairs, sorted by average descending and then by name ascending. It raises `ValueError` if `n` is not an integer of at least 1.

## Grading note

The letter grade is based on the rounded 2-decimal average, so it always matches the value that `average()` reports. For example, an average of 89.5 gives `'B'` and an average of 79.5 gives `'C'`.
