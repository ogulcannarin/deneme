# Project Schedule Engine

A pure-Python, in-memory engine in `schedule_engine.py` that computes an integer-day project calendar.

## Model

Tasks are given as a mapping from task id to `(duration_days, depends_on, person)`, for example:

```python
from schedule_engine import Scheduler

scheduler = Scheduler({
    'design': (3, (), 'ana'),
    'build': (5, ('design',), 'ali'),
})
scheduler.compute()  # {'design': (0, 3), 'build': (3, 8)}
```

- Days are integers counted from 0; finish days are exclusive.
- A person works on at most one started task at a time.
- A task starts only after all its dependencies have finished and on a day when its person is not on leave.
- A task that is running when its person goes on leave pauses and resumes with its remaining days after the leave.

## API

- `Scheduler(tasks)`: validates the task specs and the dependency graph. Unknown dependencies raise `KeyError`; self-dependencies, cycles, malformed specs and negative durations raise `ValueError`.
- `compute()`: returns the calendar as `{task_id: (start_day, finish_day)}`. Every call recalculates the calendar from the stored state.
- `delay_task(task_id, extra_days)`: adds stored extra days to a task and returns the recalculated calendar. An unknown id raises `KeyError`; a negative or non-integer value raises `ValueError`.
- `person_leave(person, first_day, last_day)`: stores an inclusive leave range and returns the recalculated calendar. Invalid days raise `ValueError`.
- `critical_tasks()`: returns the sorted ids of tasks whose one-day extension increases the project finish, taking the person rule into account.
- `project_finish()`: returns the day on which the last task finishes.

Started tasks keep their start day when a delay or leave is added; tasks that have not started are moved by the recalculation.
