# job_planner

A small standard-library Python module that simulates a build scheduler with a limited number of workers.

## Public API

- `plan(jobs, workers)`: `jobs` maps a job name to a `(duration, dependency_names)` pair. Returns a dict mapping each job name to `(start, end)` with `end = start + duration`. Time starts at 0. A job starts as soon as all of its dependencies have finished and a worker is idle. When more jobs are ready than there are idle workers, the longer job goes first, and equal durations are broken by the smaller name. Started jobs are never preempted.
- `makespan(schedule)`: the largest end time in a schedule, or 0 for an empty schedule.
- `critical_length(jobs)`: the longest dependency-chain duration sum, as if workers were unlimited, or 0 for empty input.

## Validation

All invalid input raises `ValueError`. This covers `workers < 1` or a non-integer `workers`, a duration that is not a positive integer, a dependency on an unknown job, a job that depends on itself, and dependency cycles (including indirect ones).

## Example

```python
from job_planner import plan, makespan

jobs = {'a': (3, []), 'b': (2, []), 'c': (1, ['a']), 'd': (4, ['b'])}
schedule = plan(jobs, 1)
# {'a': (0, 3), 'b': (3, 5), 'd': (5, 9), 'c': (9, 10)}
makespan(schedule)  # 10
```
