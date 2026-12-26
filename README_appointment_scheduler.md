# Appointment Scheduler

A standard-library Python 3.10 module that books conflict-free, single-employee appointments.

## Usage

```python
from datetime import datetime, timedelta, timezone
from appointment_scheduler import Scheduler

utc = timezone.utc
sched = Scheduler()
sched.add_availability('alice', datetime(2024, 5, 1, 9, tzinfo=utc), datetime(2024, 5, 1, 17, tzinfo=utc))

record = sched.book('Ayse', False, datetime(2024, 5, 1, 10, tzinfo=utc), datetime(2024, 5, 1, 11, tzinfo=utc))
# record -> {'customer': 'Ayse', 'employee': 'alice', 'start': ..., 'end': ..., 'priority': False}
```

## API

- `Scheduler()` creates an independent in-memory scheduler.
- `add_availability(employee, start, end)` adds a free interval for an employee. Intervals may cross midnight. Overlapping or touching intervals are merged.
- `book(customer, priority, start, end, employees=None)` books the span for one employee. When `employees` is omitted, all added employees are considered in insertion order. Returns a record dict or `None` when nobody is free.
- `book_many(requests)` books a list of request mappings (keys: `customer`, `start`, `end`, optional `priority` and `employees`). Priority requests are placed first among the requests of this call, then the rest in input order. Results are returned in input order.

## Rules

- All datetimes must be timezone-aware. Naive datetimes raise `ValueError`.
- `end` must be strictly later than `start`, otherwise `ValueError` is raised.
- All instants are stored and returned in UTC.
- Spans must lie fully inside one free interval of the employee.
- Two bookings of the same employee may not overlap. Back-to-back bookings are allowed.
- Existing bookings are never removed. Priority only resolves competition among requests submitted together in one `book_many` call.
- Validation runs before any state change, so an invalid `book_many` call leaves the scheduler unchanged.
