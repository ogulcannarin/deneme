"""Shift-based payroll calculation with exact half-up kurus rounding."""

from fractions import Fraction

from overtime_rules import split_week, week_of
from shift_entry import Shift


class Payroll:
    """Tracks shifts per worker and computes payroll summaries."""

    def __init__(self, rates: dict[str, int]) -> None:
        self._rates: dict[str, int] = dict(rates)
        self._shifts: dict[str, list[Shift]] = {}

    def add(self, shift: Shift) -> None:
        """Register a shift for a known worker, rejecting same-worker overlaps."""
        if shift.worker not in self._rates:
            raise KeyError(shift.worker)
        existing = self._shifts.setdefault(shift.worker, [])
        start, end = shift.span()
        for other in existing:
            other_start, other_end = other.span()
            if start < other_end and other_start < end:
                raise ValueError("shift overlaps an existing shift for this worker")
        existing.append(shift)

    def summary(self, worker: str) -> dict[str, int]:
        """Return regular, overtime and night minutes plus pay in kurus."""
        if worker not in self._rates:
            raise KeyError(worker)
        shifts = self._shifts.get(worker, [])
        day_minutes: dict[int, int] = {}
        night = 0
        for shift in shifts:
            day_minutes[shift.day] = day_minutes.get(shift.day, 0) + shift.minutes()
            night += shift.night_minutes()

        weeks: dict[int, dict[int, int]] = {}
        for day, minutes in day_minutes.items():
            weeks.setdefault(week_of(day), {})[day] = minutes

        regular = 0
        overtime = 0
        for week_days in weeks.values():
            week_regular, week_overtime = split_week(week_days)
            regular += week_regular
            overtime += week_overtime

        rate = self._rates[worker]
        exact = (
            Fraction(regular * rate)
            + Fraction(overtime * rate * 3, 2)
            + Fraction(night * rate, 4)
        ) / 60
        pay = int((exact + Fraction(1, 2)) // 1)
        return {"regular": regular, "overtime": overtime, "night": night, "pay": pay}
