# opening_hours

A standard-library-only Python module that tells whether a shop is open at a given day and time.

## Usage

```python
from opening_hours import is_open

is_open('Pzt-Cum 09:00-18:00; Cmt 10:00-14:00', 'Pzt', '13:45')  # True
is_open('Cmt 20:00-02:00', 'Paz', '01:00')  # True
```

## Format

- Segments are separated by `;`.
- Each segment is `<day spec> <start>-<end>`, with times as `HH:MM`.
- Day specs are single codes (`Pzt`, `Sal`, `Çar`, `Per`, `Cum`, `Cmt`, `Paz`) or ranges such as `Pzt-Cum` or `Cum-Cmt`. Ranges wrap across the end of the week.
- Days not listed are closed.
- The opening time is inclusive and the closing time is exclusive.
- A segment whose end is not after its start runs overnight. Its post-midnight part belongs to the following day.

## Errors

Malformed day codes, times, or segments raise `ValueError`. Non-string arguments raise `TypeError`.
