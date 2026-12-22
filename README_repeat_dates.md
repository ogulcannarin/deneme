# repeat_dates

Standard-library helpers for computing the dates of a recurring agenda event.

## API

- `occurrences(rule, start, until) -> list[date]`: event dates from `start` to `until` (both inclusive), ascending. Returns `[]` when `until < start`.
- `next_after(rule, start, day) -> date | None`: first event date strictly after `day`, or `None` when the occurrence limit is exhausted.

## Rules

- `daily` and `daily/N` (every N days, N >= 1)
- `weekly:pzt,sal,çar,per,cum,cmt,paz` (comma-separated, no spaces, duplicates ignored)
- `monthly` (same day of month; months without that day are skipped)
- `monthly:last` (last day of each month)
- `yearly` (same month and day; 29 February only in leap years)
- Any rule may end with ` x K` (K >= 1) to cap the total number of occurrences. Only real occurrences count toward K.

Invalid rules, unknown weekday names, empty weekday lists, and N or K values that are not positive integers raise `ValueError`.
