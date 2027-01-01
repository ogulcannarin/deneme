from datetime import date, timedelta
from typing import Optional


class Membership:
    def __init__(self, member_id: str, start: date, duration_days: int) -> None:
        if isinstance(duration_days, bool) or not isinstance(duration_days, int) or duration_days <= 0:
            raise ValueError('duration_days must be a positive integer')
        self.member_id = member_id
        self.start = start
        self.duration_days = duration_days
        self.end_date: date = start + timedelta(days=duration_days)
        self._freezes: list[tuple[date, date]] = []

    def freeze(self, freeze_start: date, freeze_end: date) -> None:
        if freeze_end < freeze_start:
            raise ValueError('freeze_end must not be before freeze_start')
        days = (freeze_end - freeze_start).days
        if days == 0:
            return
        for old_start, old_end in self._freezes:
            if freeze_start < old_end and old_start < freeze_end:
                raise ValueError('freeze overlaps an existing freeze')
        self._freezes.append((freeze_start, freeze_end))
        self.end_date = self.end_date + timedelta(days=days)

    def unfreeze(self, on: date) -> None:
        index = self._active_freeze_index(on)
        if index is None:
            raise ValueError('membership is not frozen on this date')
        freeze_start, freeze_end = self._freezes[index]
        unused_days = (freeze_end - on).days
        self.end_date = self.end_date - timedelta(days=unused_days)
        if on == freeze_start:
            del self._freezes[index]
        else:
            self._freezes[index] = (freeze_start, on)

    def status(self, on: date) -> str:
        if self._active_freeze_index(on) is not None:
            return 'frozen'
        last_end = self._last_freeze_end()
        if on >= self.end_date and (last_end is None or on > last_end):
            return 'expired'
        return 'active'

    def _active_freeze_index(self, on: date) -> Optional[int]:
        for index, (freeze_start, freeze_end) in enumerate(self._freezes):
            if freeze_start <= on < freeze_end:
                return index
        return None

    def _last_freeze_end(self) -> Optional[date]:
        if not self._freezes:
            return None
        return max(freeze_end for _, freeze_end in self._freezes)
