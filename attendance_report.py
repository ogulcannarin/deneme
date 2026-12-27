from datetime import date
from typing import Iterable


def monthly_attendance(year: int, month: int, attendances: Iterable[tuple[str, str, date, bool]]) -> dict[str, int]:
    if isinstance(month, bool) or not isinstance(month, int) or not 1 <= month <= 12:
        raise ValueError('month must be an integer from 1 to 12')
    counts: dict[str, int] = {}
    for member_id, _class_name, on, attended in attendances:
        counts.setdefault(member_id, 0)
        if attended and on.year == year and on.month == month:
            counts[member_id] += 1
    return counts
