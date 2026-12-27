# Operating Room Planning Engine

A pure-Python, standard-library scheduler for one operating day.

## Usage

```python
from operating_planner import Planner, Surgery, plan_day

plan = plan_day(['R1', 'R2'], {'laser': 1},
                [Surgery('s1', 'Dr. Ayse Kaya', ('laser',), 90, False, False)],
                30, 480, 1020)
plan['s1']          # ('s1', 'R1', 480, 570)
plan.assignments    # [('s1', 'R1', 480, 570)]
plan.postponed      # []
```

## Rules

- Each room is cleaned for a fixed `cleaning_minutes` between consecutive surgeries.
- A surgeon performs one surgery at a time (exact string match).
- Each device name has a fixed count; concurrent use may not exceed it.
- Surgeries are placed at the earliest feasible start that ends by `day_end_minute`.
- Emergencies are placed first. A new emergency is inserted without moving anything if possible; otherwise planned, unstarted surgeries may be displaced and are reported in `postponed`. Emergencies are never displaced by other emergencies.
- `report_overrun` keeps the plan if the new end causes no conflict; otherwise unstarted surgeries are re-placed from the current minute.
- Postponed surgeries are retried in original order whenever the plan changes.
- A surgery is treated as started if its `started` flag is set or its start is at or before the current minute; started surgeries never move.
