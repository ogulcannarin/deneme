# Gym membership and class booking

A standard-library Python module for gym memberships and class scheduling.

## Files

- membership.py: Membership class. Tracks the end date, freezes and early unfreezes. A freeze extends the end date by the number of frozen days; an early unfreeze keeps only the days actually frozen.
- gym_schedule.py: GymSchedule class. Dated class sessions with capacity, first-in-first-out waitlist with automatic promotion on cancellation, and a 7-day booking block after an unannounced no-show.
- attendance_report.py: monthly_attendance function. Counts attended classes per member for one calendar month.

## Usage

    from datetime import date
    from membership import Membership
    from gym_schedule import GymSchedule
    from attendance_report import monthly_attendance

    m = Membership('m1', date(2026, 6, 1), 30)
    m.status(date(2026, 6, 30))  # 'active'

    schedule = GymSchedule()
    schedule.add_session('Yoga', date(2026, 6, 3), 2)
    schedule.book('m1', 'Yoga', date(2026, 6, 3), date(2026, 6, 1))  # 'booked'

    monthly_attendance(2026, 6, [('m1', 'Yoga', date(2026, 6, 3), True)])  # {'m1': 1}

## Rules

- Membership end date is the start plus the duration. It is expired on the end date unless a freeze ends on or after it.
- A frozen period covers its start day up to, but not including, its end day.
- Each dated session has its own capacity. Extra members wait in arrival order.
- A no-show without advance notice blocks new bookings by that member for 7 days from the no-show date. Members who gave notice are not blocked.
