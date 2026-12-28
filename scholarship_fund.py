"""Pure in-memory scholarship fund allocator.

Applicants are ranked by income level (lower first), then by GPA (higher first),
then by arrival order. Each awarded student receives a fixed monthly amount for
months 1..12 while the annual budget allows it.
"""

import math
from dataclasses import dataclass
from typing import Any, Dict, List, Tuple, Union

Number = Union[int, float]
Payment = Tuple[str, int, float]

MONTHS_PER_YEAR = 12
VALID_REASONS = ('lost eligibility', 'left school')
_EPS = 1e-9


def _as_number(value: Any, name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(name + ' must be a number')
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(name + ' must be a finite number')
    return result


def _as_month(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError('month must be an int')
    if not 1 <= value <= MONTHS_PER_YEAR:
        raise ValueError('month must be between 1 and 12')
    return value


@dataclass(frozen=True)
class Applicant:
    student_id: str
    income_level: float
    gpa: float
    order: int


class Fund:
    def __init__(self, annual_budget: Number, monthly_amount: Number = 500.0) -> None:
        budget = _as_number(annual_budget, 'annual_budget')
        monthly = _as_number(monthly_amount, 'monthly_amount')
        if budget < 0:
            raise ValueError('annual_budget must not be negative')
        if monthly <= 0:
            raise ValueError('monthly_amount must be positive')
        self._annual_budget = budget
        self._monthly_amount = monthly
        self._applicants: Dict[str, Applicant] = {}
        self._next_order = 0
        self._allocated = False
        self._payments: List[Payment] = []
        self._removed: Dict[str, Tuple[str, int]] = {}

    @property
    def annual_budget(self) -> float:
        return self._annual_budget

    @property
    def monthly_amount(self) -> float:
        return self._monthly_amount

    def add_applicant(self, student_id: str, income_level: Number, gpa: Number) -> None:
        if not isinstance(student_id, str):
            raise TypeError('student_id must be a string')
        if not student_id.strip():
            raise ValueError('student_id must not be empty')
        if self._allocated:
            raise ValueError('cannot add applicants after allocate()')
        if student_id in self._applicants:
            raise ValueError('duplicate student_id: ' + student_id)
        income = _as_number(income_level, 'income_level')
        grade = _as_number(gpa, 'gpa')
        self._applicants[student_id] = Applicant(student_id, income, grade, self._next_order)
        self._next_order += 1

    def ranking(self) -> List[str]:
        """Return student ids in award order."""
        return [applicant.student_id for applicant in self._ranked()]

    def allocate(self) -> List[Payment]:
        if self._allocated:
            return list(self._payments)
        self._allocated = True
        for applicant in self._ranked():
            for month in range(1, MONTHS_PER_YEAR + 1):
                if not self._can_pay():
                    break
                self._payments.append((applicant.student_id, month, self._monthly_amount))
        self._check_budget()
        return list(self._payments)

    def remove_student(self, student_id: str, reason: str, month: int) -> None:
        if not self._allocated:
            raise ValueError('allocate() must be called before remove_student()')
        if not isinstance(student_id, str):
            raise TypeError('student_id must be a string')
        if student_id not in self._applicants:
            raise KeyError(student_id)
        if student_id in self._removed:
            raise ValueError('student already removed: ' + student_id)
        if reason not in VALID_REASONS:
            raise ValueError('reason must be one of: ' + ', '.join(VALID_REASONS))
        cut_month = _as_month(month)

        freed_months = sorted(
            payment[1]
            for payment in self._payments
            if payment[0] == student_id and payment[1] >= cut_month
        )
        self._payments = [
            payment
            for payment in self._payments
            if not (payment[0] == student_id and payment[1] >= cut_month)
        ]
        self._removed[student_id] = (reason, cut_month)
        self._reallocate(freed_months)
        self._check_budget()

    def report(self) -> Dict[str, Any]:
        spent = self._spent()
        return {
            'payments': list(self._payments),
            'total_paid': spent,
            'budget_left': float(round(self._annual_budget - spent, 2)),
        }

    def _ranked(self) -> List[Applicant]:
        return sorted(
            self._applicants.values(),
            key=lambda a: (a.income_level, -a.gpa, a.order),
        )

    def _spent(self) -> float:
        return float(round(math.fsum(payment[2] for payment in self._payments), 2))

    def _can_pay(self) -> bool:
        return self._spent() + self._monthly_amount <= self._annual_budget + _EPS

    def _check_budget(self) -> None:
        if self._spent() > self._annual_budget + _EPS:
            raise RuntimeError('internal error: total paid exceeds annual budget')

    def _reallocate(self, freed_months: List[int]) -> None:
        pending = list(freed_months)
        if not pending:
            return
        for applicant in self._ranked():
            if not pending:
                break
            sid = applicant.student_id
            if sid in self._removed:
                continue
            paid = {payment[1] for payment in self._payments if payment[0] == sid}
            still_free: List[int] = []
            for month in pending:
                if month not in paid and self._can_pay():
                    self._payments.append((sid, month, self._monthly_amount))
                    paid.add(month)
                else:
                    still_free.append(month)
            pending = still_free
