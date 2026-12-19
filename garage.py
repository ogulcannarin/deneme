SIZES: tuple[str, ...] = ('small', 'medium', 'large')

KIND_SIZES: dict[str, tuple[str, ...]] = {
    'motorcycle': ('small', 'medium', 'large'),
    'car': ('medium', 'large'),
    'van': ('large',),
}

HOURLY_RATE: dict[str, int] = {
    'motorcycle': 100,
    'car': 200,
    'van': 350,
}

FREE_MINUTES = 15
DAY_MINUTES = 1440
DAILY_CAP = 2000


class GarageFull(Exception):
    pass


def calculate_fee(kind: str, minutes: int) -> int:
    if minutes <= FREE_MINUTES:
        return 0
    rate = HOURLY_RATE[kind]
    days, rest = divmod(minutes, DAY_MINUTES)
    hours = -(-rest // 60)
    return days * DAILY_CAP + min(DAILY_CAP, hours * rate)


class Garage:
    def __init__(self, levels: list[dict[str, int]]) -> None:
        self._free: list[dict[str, int]] = []
        for level in levels:
            counts: dict[str, int] = {size: 0 for size in SIZES}
            for size, count in level.items():
                if size not in counts:
                    raise ValueError('unknown size: ' + str(size))
                if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                    raise ValueError('invalid space count for size ' + size)
                counts[size] = count
            self._free.append(counts)
        self._parked: dict[str, tuple[int, str, str, int]] = {}

    def park(self, plate: str, kind: str, minute: int) -> tuple[int, str]:
        if plate in self._parked:
            raise ValueError('plate already parked: ' + str(plate))
        if kind not in KIND_SIZES:
            raise ValueError('unknown vehicle kind: ' + str(kind))
        for level_index, counts in enumerate(self._free):
            for size in KIND_SIZES[kind]:
                if counts[size] > 0:
                    counts[size] -= 1
                    self._parked[plate] = (level_index, size, kind, minute)
                    return level_index, size
        raise GarageFull('no suitable space available for ' + kind)

    def leave(self, plate: str, minute: int) -> int:
        if plate not in self._parked:
            raise KeyError(plate)
        level_index, size, kind, entry = self._parked[plate]
        if minute < entry:
            raise ValueError('exit minute is before entry minute')
        fee = calculate_fee(kind, minute - entry)
        self._free[level_index][size] += 1
        del self._parked[plate]
        return fee

    def where(self, plate: str) -> tuple[int, str] | None:
        record = self._parked.get(plate)
        if record is None:
            return None
        return record[0], record[1]

    def free(self, level: int, size: str) -> int:
        return self._free[level][size]
