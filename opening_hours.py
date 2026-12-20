import re
from dataclasses import dataclass

DAY_CODES: tuple[str, ...] = ('Pzt', 'Sal', 'Çar', 'Per', 'Cum', 'Cmt', 'Paz')
_DAY_INDEX: dict[str, int] = {code: index for index, code in enumerate(DAY_CODES)}
_DAYS_IN_WEEK = 7
_MINUTES_PER_HOUR = 60
_HOURS_PER_DAY = 24
_TIME_PATTERN = re.compile(r'([0-9]{2}):([0-9]{2})')


@dataclass(frozen=True)
class _Segment:
    days: frozenset[int]
    start: int
    end: int

    @property
    def overnight(self) -> bool:
        return self.end <= self.start


def _parse_day(code: str) -> int:
    if not isinstance(code, str):
        raise TypeError('day must be a string')
    if code not in _DAY_INDEX:
        raise ValueError('unknown day code: ' + repr(code))
    return _DAY_INDEX[code]


def _expand_days(spec: str) -> frozenset[int]:
    if '-' in spec:
        parts = spec.split('-')
        if len(parts) != 2:
            raise ValueError('malformed day range: ' + repr(spec))
        first = _parse_day(parts[0])
        last = _parse_day(parts[1])
        steps = (last - first) % _DAYS_IN_WEEK
        return frozenset((first + offset) % _DAYS_IN_WEEK for offset in range(steps + 1))
    return frozenset({_parse_day(spec)})


def parse_time(value: str) -> int:
    """Convert 'HH:MM' into minutes since midnight, validating bounds."""
    if not isinstance(value, str):
        raise TypeError('time must be a string')
    match = _TIME_PATTERN.fullmatch(value)
    if match is None:
        raise ValueError('malformed time: ' + repr(value))
    hour = int(match.group(1))
    minute = int(match.group(2))
    if hour > _HOURS_PER_DAY - 1 or minute > _MINUTES_PER_HOUR - 1:
        raise ValueError('time out of range: ' + repr(value))
    return hour * _MINUTES_PER_HOUR + minute


def _parse_segment(text: str) -> _Segment:
    parts = text.split()
    if len(parts) != 2:
        raise ValueError('malformed segment: ' + repr(text))
    day_spec, time_range = parts
    bounds = time_range.split('-')
    if len(bounds) != 2:
        raise ValueError('malformed time range: ' + repr(time_range))
    days = _expand_days(day_spec)
    start = parse_time(bounds[0])
    end = parse_time(bounds[1])
    return _Segment(days=days, start=start, end=end)


def _parse_hours(hours: str) -> list[_Segment]:
    if not isinstance(hours, str):
        raise TypeError('hours must be a string')
    segments: list[_Segment] = []
    for raw in hours.split(';'):
        text = raw.strip()
        if not text:
            continue
        segments.append(_parse_segment(text))
    return segments


def is_open(hours: str, day: str, time: str) -> bool:
    """Return True when the shop described by hours is open on day at time."""
    day_index = _parse_day(day)
    minute = parse_time(time)
    segments = _parse_hours(hours)
    previous_day = (day_index - 1) % _DAYS_IN_WEEK
    for segment in segments:
        if segment.overnight:
            if day_index in segment.days and minute >= segment.start:
                return True
            if previous_day in segment.days and minute < segment.end:
                return True
        elif day_index in segment.days and segment.start <= minute < segment.end:
            return True
    return False
