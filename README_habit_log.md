# habit_log

A small habit tracker library built on the Python standard library and SQLite.

## Usage

    from habit_log import HabitLog

    log = HabitLog('/tmp/habits.db')
    log.add('run', [0, 2, 4])
    log.check('run', '2026-03-02')
    log.streak('run', '2026-03-02')
    log.close()

## Rules

- Dates are strings in the form YYYY-MM-DD and must be real calendar dates.
- Weekdays are integers from 0 (Monday) to 6 (Sunday).
- Habit names are case-sensitive.
- streak skips today when it is a planned day that is not done yet.
- longest and streak ignore unplanned days; a planned day that is not done breaks a run.
- rate returns None when no day in the range is planned.
- uncheck on a day the habit is not planned for returns False.
