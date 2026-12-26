# Hospital Scheduler

A Python 3.10 standard-library library for hospital appointments.

## Usage

```python
from datetime import datetime
from hospital_scheduler import Scheduler

s = Scheduler()
s.add_doctor('d1', 'cardio', datetime(2024, 1, 1, 8, 0), datetime(2024, 1, 1, 17, 0))
appt = s.book('p1', 'cardio', 'd1', datetime(2024, 1, 1, 9, 0), datetime(2024, 1, 1, 10, 0), 2)
s.join_waitlist('p2', 'cardio', 'd1', datetime(2024, 1, 1, 9, 0), datetime(2024, 1, 1, 10, 0), 1)
next_appt = s.cancel(appt.id)  # p2 receives the freed slot
```

## Rules

- Appointments must fall within the doctor's working hours (inclusive bounds) and match the doctor's branch.
- The same doctor and the same patient cannot have overlapping appointments. Touching endpoints are allowed.
- Cancelling an appointment frees its slot. The waiting patient with the same doctor, branch, start and end is placed in order of higher urgency value first, then arrival order. The new appointment is returned, or None if nobody can be placed.
