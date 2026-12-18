"""Weekly overtime split with daily and weekly caps."""

DAILY_CAP_MINUTES = 480
WEEKLY_CAP_MINUTES = 2400
DAYS_PER_WEEK = 7


def week_of(day: int) -> int:
    """Return the week index that contains the given day."""
    return day // DAYS_PER_WEEK


def split_week(day_minutes: dict[int, int]) -> tuple[int, int]:
    """Split one week's per-day minutes into (normal, overtime).

    Minutes above the daily cap are overtime. Remaining normal minutes above
    the weekly cap are also moved to overtime.
    """
    normal = 0
    overtime = 0
    for minutes in day_minutes.values():
        normal += min(minutes, DAILY_CAP_MINUTES)
        overtime += max(0, minutes - DAILY_CAP_MINUTES)
    if normal > WEEKLY_CAP_MINUTES:
        overtime += normal - WEEKLY_CAP_MINUTES
        normal = WEEKLY_CAP_MINUTES
    return normal, overtime
