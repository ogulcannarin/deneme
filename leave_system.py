"""In-memory annual leave management with team concurrency limits and manager approval."""
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Union

PENDING = "pending"
APPROVED = "approved"
REJECTED = "rejected"


def entitlement_days(years_of_service: Union[int, float]) -> int:
    """Return annual leave days by seniority (Turkish Labour Law 4857, Art. 53)."""
    if not years_of_service >= 0:
        raise ValueError("years_of_service must be a non-negative number")
    if years_of_service < 1:
        return 0
    if years_of_service <= 5:
        return 14
    if years_of_service < 15:
        return 20
    return 26


def _to_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        return date.fromisoformat(value)
    raise TypeError("dates must be date objects or ISO formatted strings")


@dataclass
class _Employee:
    employee_id: Any
    team: Any
    entitlement: int
    remaining: int


@dataclass
class _LeaveRequest:
    request_id: int
    employee_id: Any
    team: Any
    start: date
    end: date
    status: str


class LeaveSystem:
    """Track leave entitlements, requests, approvals and team concurrency."""

    def __init__(self, team_limit: int) -> None:
        if isinstance(team_limit, bool) or not isinstance(team_limit, int):
            raise TypeError("team_limit must be an int")
        if team_limit < 0:
            raise ValueError("team_limit must not be negative")
        self._team_limit: int = team_limit
        self._employees: Dict[Any, _Employee] = {}
        self._managers: Dict[Any, Any] = {}
        self._requests: Dict[int, _LeaveRequest] = {}
        self._next_id: int = 1

    def add_employee(self, employee_id: Any, team: Any, years_of_service: Union[int, float]) -> None:
        if employee_id in self._employees:
            raise ValueError(f"employee already registered: {employee_id!r}")
        entitlement = entitlement_days(years_of_service)
        self._employees[employee_id] = _Employee(employee_id, team, entitlement, entitlement)

    def set_team_manager(self, team: Any, manager_id: Any) -> None:
        self._managers[team] = manager_id

    def remaining_days(self, employee_id: Any) -> int:
        return self._get_employee(employee_id).remaining

    def request_leave(self, employee_id: Any, start: Any, end: Any) -> int:
        employee = self._get_employee(employee_id)
        start_day = _to_date(start)
        end_day = _to_date(end)
        if end_day < start_day:
            raise ValueError("end must not be before start")
        if self._max_approved_concurrency(employee.team, start_day, end_day) >= self._team_limit:
            raise ValueError("team leave limit reached for the requested period")
        request_id = self._next_id
        self._next_id += 1
        self._requests[request_id] = _LeaveRequest(
            request_id, employee_id, employee.team, start_day, end_day, PENDING
        )
        return request_id

    def decide(self, request_id: int, manager_id: Any, approve: bool) -> None:
        request = self._get_request(request_id)
        if request.team not in self._managers or self._managers[request.team] != manager_id:
            raise ValueError("only the manager recorded for the employee's team may decide")
        if request.status != PENDING:
            raise ValueError("request has already been decided")
        if not approve:
            request.status = REJECTED
            return
        if self._max_approved_concurrency(request.team, request.start, request.end) >= self._team_limit:
            raise ValueError("team leave limit reached for the requested period")
        employee = self._employees[request.employee_id]
        days = (request.end - request.start).days + 1
        if days > employee.remaining:
            raise ValueError("insufficient remaining leave days")
        request.status = APPROVED
        employee.remaining -= days

    def request_status(self, request_id: int) -> str:
        return self._get_request(request_id).status

    def report(self) -> List[Dict[str, Any]]:
        employees = sorted(self._employees.values(), key=lambda item: item.employee_id)
        return [
            {
                "employee_id": item.employee_id,
                "team": item.team,
                "entitlement": item.entitlement,
                "remaining": item.remaining,
            }
            for item in employees
        ]

    def _get_employee(self, employee_id: Any) -> _Employee:
        if employee_id not in self._employees:
            raise KeyError(f"unknown employee: {employee_id!r}")
        return self._employees[employee_id]

    def _get_request(self, request_id: int) -> _LeaveRequest:
        if request_id not in self._requests:
            raise KeyError(f"unknown request: {request_id!r}")
        return self._requests[request_id]

    def _max_approved_concurrency(self, team: Any, start: date, end: date) -> int:
        """Return the highest number of approved same-team leaves on any day in [start, end]."""
        counts: Dict[date, int] = {}
        for request in self._requests.values():
            if request.status != APPROVED or request.team != team:
                continue
            low = max(request.start, start)
            high = min(request.end, end)
            if low > high:
                continue
            day = low
            while day <= high:
                counts[day] = counts.get(day, 0) + 1
                day += timedelta(days=1)
        return max(counts.values(), default=0)
