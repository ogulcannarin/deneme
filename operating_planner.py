from dataclasses import dataclass, replace


def _as_int(value: object, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError(f'{name} must be an int, got {type(value).__name__}')
    return value


@dataclass
class Surgery:
    id: str
    surgeon: str
    devices: tuple
    duration_minutes: int
    emergency: bool = False
    started: bool = False


class DayPlan(dict):
    # Maps surgery id to (id, room, start_minute, end_minute).
    # assignments: list of (id, room, start, end) sorted by start; postponed: list of ids.

    def __init__(self, assignments: list, postponed: list) -> None:
        super().__init__()
        self.assignments = list(assignments)
        self.postponed = list(postponed)
        for sid, room, start, end in self.assignments:
            self[sid] = (sid, room, start, end)


class Planner:
    def __init__(self, rooms, device_counts, surgeries, cleaning_minutes, day_start_minute, day_end_minute) -> None:
        self._rooms = []
        for room in rooms:
            if not isinstance(room, str):
                raise TypeError('room names must be strings')
            self._rooms.append(room)
        if len(set(self._rooms)) != len(self._rooms):
            raise ValueError('room names must be unique')
        self._devices = {}
        for name, count in dict(device_counts).items():
            count = _as_int(count, 'device count')
            if count < 0:
                raise ValueError(f'device count for {name!r} must not be negative')
            self._devices[name] = count
        self._cleaning = _as_int(cleaning_minutes, 'cleaning_minutes')
        self._day_start = _as_int(day_start_minute, 'day_start_minute')
        self._day_end = _as_int(day_end_minute, 'day_end_minute')
        if self._cleaning < 0:
            raise ValueError('cleaning_minutes must not be negative')
        if self._day_end <= self._day_start:
            raise ValueError('day_end_minute must be after day_start_minute')
        self._surgeries = {}
        self._order = []
        self.assign = {}
        for surgery in surgeries:
            self._register(surgery)
        self._rebuild(self._day_start, set())
        self.plan = self._make_plan()

    def add_emergency(self, surgery: Surgery, current_minute: int) -> DayPlan:
        now = _as_int(current_minute, 'current_minute')
        new = self._register(replace(surgery, emergency=True))
        earliest = max(self._day_start, now)
        spot = self._earliest_slot(new, self._placed(), earliest)
        if spot is not None:
            room, start = spot
            self.assign[new.id] = (room, start, start + new.duration_minutes)
            self._retry_postponed(now)
        else:
            keep = set(self._fixed_ids(now))
            keep |= {sid for sid in self.assign if self._surgeries[sid].emergency}
            self._rebuild(now, keep)
        self.plan = self._make_plan()
        return self.plan

    def report_overrun(self, surgery_id: str, actual_end_minute: int, current_minute: int) -> DayPlan:
        now = _as_int(current_minute, 'current_minute')
        end = _as_int(actual_end_minute, 'actual_end_minute')
        if surgery_id not in self._surgeries:
            raise KeyError(f'unknown surgery id: {surgery_id}')
        if surgery_id not in self.assign:
            raise ValueError(f'surgery {surgery_id} is not scheduled')
        room, start, _old_end = self.assign[surgery_id]
        if end <= start:
            raise ValueError('actual end must be after the start')
        old = self._surgeries[surgery_id]
        self._surgeries[surgery_id] = replace(old, duration_minutes=end - start)
        surgery = self._surgeries[surgery_id]
        self.assign[surgery_id] = (room, start, end)
        fits = end <= self._day_end and not self._conflicts(
            room, start, end, surgery.surgeon, surgery.devices, self._placed(exclude=surgery_id))
        if fits:
            self._retry_postponed(now)
        else:
            keep = set(self._fixed_ids(now))
            keep.add(surgery_id)
            self._rebuild(now, keep)
        self.plan = self._make_plan()
        return self.plan

    def _register(self, surgery: Surgery) -> Surgery:
        if not isinstance(surgery.id, str) or not surgery.id:
            raise ValueError('surgery id must be a non-empty string')
        if surgery.id in self._surgeries:
            raise ValueError(f'duplicate surgery id: {surgery.id}')
        if not isinstance(surgery.surgeon, str):
            raise TypeError('surgeon must be a string')
        if isinstance(surgery.devices, str):
            devices = (surgery.devices,)
        else:
            devices = tuple(surgery.devices)
        for dev in devices:
            if dev not in self._devices:
                raise ValueError(f'unknown device {dev!r} for surgery {surgery.id}')
        duration = _as_int(surgery.duration_minutes, 'duration_minutes')
        if duration <= 0:
            raise ValueError(f'duration of surgery {surgery.id} must be positive')
        normalized = Surgery(
            id=surgery.id,
            surgeon=surgery.surgeon,
            devices=devices,
            duration_minutes=duration,
            emergency=bool(surgery.emergency),
            started=bool(surgery.started),
        )
        self._surgeries[normalized.id] = normalized
        self._order.append(normalized.id)
        return normalized

    def _slot(self, sid: str, room: str, start: int, end: int) -> tuple:
        s = self._surgeries[sid]
        return (sid, room, start, end, s.surgeon, s.devices)

    def _placed(self, exclude: str | None = None) -> list:
        return [self._slot(sid, room, a, b)
                for sid, (room, a, b) in self.assign.items() if sid != exclude]

    def _fixed_ids(self, now: int) -> list:
        return [sid for sid, (_room, a, _b) in self.assign.items()
                if self._surgeries[sid].started or a <= now]

    def _conflicts(self, room: str, start: int, end: int, surgeon: str, devices: tuple, placed: list) -> bool:
        for _sid, r, a, b, s, devs in placed:
            if r == room and not (start >= b + self._cleaning or end + self._cleaning <= a):
                return True
            if s == surgeon and not (start >= b or end <= a):
                return True
        for dev in set(devices):
            if self._devices[dev] < 1:
                return True
            users = [(a, b) for _sid, _r, a, b, _s, devs in placed
                     if dev in devs and a < end and start < b]
            if not users:
                continue
            points = [start] + [a for a, _b in users if start <= a < end]
            for p in points:
                if 1 + sum(1 for a, b in users if a <= p < b) > self._devices[dev]:
                    return True
        return False

    def _earliest_slot(self, surgery: Surgery, placed: list, earliest: int):
        duration = surgery.duration_minutes
        best = None
        for room in self._rooms:
            candidates = {earliest}
            for _sid, r, _a, b, s, devs in placed:
                if r == room:
                    candidates.add(b + self._cleaning)
                if s == surgery.surgeon or any(d in devs for d in surgery.devices):
                    candidates.add(b)
            for start in sorted(candidates):
                if start < earliest:
                    continue
                if start + duration > self._day_end:
                    break
                if not self._conflicts(room, start, start + duration, surgery.surgeon,
                                       surgery.devices, placed):
                    if best is None or start < best[1]:
                        best = (room, start)
                    break
        return best

    def _rebuild(self, now: int, keep: set) -> None:
        earliest = max(self._day_start, now)
        placed = []
        new_assign = {}
        for sid in self._order:
            if sid in keep and sid in self.assign:
                room, a, b = self.assign[sid]
                placed.append(self._slot(sid, room, a, b))
                new_assign[sid] = (room, a, b)
        pending = [sid for sid in self._order if sid not in new_assign]
        pending.sort(key=lambda sid: not self._surgeries[sid].emergency)
        for sid in pending:
            surgery = self._surgeries[sid]
            spot = self._earliest_slot(surgery, placed, earliest)
            if spot is not None:
                room, start = spot
                end = start + surgery.duration_minutes
                placed.append(self._slot(sid, room, start, end))
                new_assign[sid] = (room, start, end)
        self.assign = new_assign

    def _retry_postponed(self, now: int) -> None:
        earliest = max(self._day_start, now)
        for sid in self._order:
            if sid in self.assign:
                continue
            surgery = self._surgeries[sid]
            spot = self._earliest_slot(surgery, self._placed(), earliest)
            if spot is not None:
                room, start = spot
                self.assign[sid] = (room, start, start + surgery.duration_minutes)

    def _make_plan(self) -> DayPlan:
        items = sorted((a, sid, room, b) for sid, (room, a, b) in self.assign.items())
        assignments = [(sid, room, a, b) for a, sid, room, b in items]
        postponed = [sid for sid in self._order if sid not in self.assign]
        return DayPlan(assignments, postponed)


def plan_day(rooms, device_counts, surgeries, cleaning_minutes, day_start_minute, day_end_minute) -> DayPlan:
    planner = Planner(rooms, device_counts, surgeries, cleaning_minutes, day_start_minute, day_end_minute)
    return planner.plan
