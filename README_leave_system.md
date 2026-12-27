# Leave System

An in-memory Python 3.10 module for annual leave management.

## Features

- `entitlement_days(years_of_service)` returns annual leave days under Turkish Labour Law 4857, Art. 53: 0 days under 1 year, 14 days for 1 to 5 years inclusive, 20 days above 5 and below 15 years, and 26 days for 15 years or more.
- `LeaveSystem(team_limit)` manages employees, team managers and leave requests.
- `add_employee(employee_id, team, years_of_service)` registers an employee with the entitlement for their seniority.
- `set_team_manager(team, manager_id)` records the only manager allowed to decide requests for a team.
- `request_leave(employee_id, start, end)` creates a pending request for an inclusive date range and returns an integer id. It is refused with `ValueError` if the team limit is already reached on any day of the range.
- `decide(request_id, manager_id, approve)` approves or rejects a pending request. Only the team's recorded manager may decide. Approval re-checks the team limit against approved leave and deducts the inclusive day count from remaining days.
- `request_status(request_id)` returns `'pending'`, `'approved'` or `'rejected'`.
- `remaining_days(employee_id)` returns the remaining leave balance.
- `report()` returns one dict per employee with `employee_id`, `team`, `entitlement` and `remaining`, sorted by `employee_id`.

## Rules

- Two leave periods conflict when they share at least one calendar day.
- Only approved leave counts toward a team's limit. Pending requests do not block each other.
- Pending requests do not reduce remaining days; only approved leave is deducted.
- Approval is refused if the employee does not have enough remaining days.

## Usage

```python
from datetime import date
from leave_system import LeaveSystem

system = LeaveSystem(team_limit=1)
system.add_employee('e1', 'A', 3)
system.set_team_manager('A', 'mgrA')
request_id = system.request_leave('e1', date(2024, 5, 10), date(2024, 5, 14))
system.decide(request_id, 'mgrA', True)
print(system.remaining_days('e1'))  # 9
```

State is held in memory only; no external services are used.
