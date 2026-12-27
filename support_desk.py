'''In-process customer support ticket desk with business-hours response tracking.

All time values are datetimes supplied by the caller. Naive datetimes are taken
as UTC; timezone-aware datetimes are converted to naive UTC. Business-hour
arithmetic uses the calendar's fixed UTC offset; nothing reads the system clock.
'''

from collections.abc import Mapping
from datetime import datetime, time, timedelta, timezone, tzinfo
from typing import Optional, Union


_MIN_OFFSET = timedelta(hours=-12)
_MAX_OFFSET = timedelta(hours=14)


def _normalize_time(value: object, name: str) -> datetime:
    '''Return value as a naive UTC datetime; raise TypeError or ValueError otherwise.'''
    if not isinstance(value, datetime):
        raise TypeError(name + ' must be a datetime.datetime')
    if value.tzinfo is None:
        return value
    if value.utcoffset() is None:
        raise ValueError(name + ' must have a fixed UTC offset')
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def _require_id(value: object, name: str) -> None:
    '''Raise TypeError or ValueError unless value is a non-empty str.'''
    if not isinstance(value, str):
        raise TypeError(name + ' must be a str')
    if not value:
        raise ValueError(name + ' must not be empty')


def _offset_from_tz(tz: object) -> timedelta:
    '''Normalize a time zone value (int hours, timedelta or tzinfo) to a UTC offset.'''
    if isinstance(tz, bool):
        raise TypeError('tz must be an integer hour offset, a timedelta or a tzinfo')
    if isinstance(tz, int):
        offset = timedelta(hours=tz)
    elif isinstance(tz, timedelta):
        offset = tz
    elif isinstance(tz, tzinfo):
        offset = tz.utcoffset(None)
        if offset is None:
            raise ValueError('tzinfo must provide a fixed UTC offset')
    else:
        raise TypeError('tz must be an integer hour offset, a timedelta or a tzinfo')
    if not _MIN_OFFSET <= offset <= _MAX_OFFSET:
        raise ValueError('tz must be between -12 and 14 hours')
    return offset


class BusinessCalendar:
    '''Weekly business hours in a fixed UTC offset.

    hours maps weekday numbers (0=Monday .. 6=Sunday) to (open, close) pairs of
    datetime.time values. Weekdays missing from the mapping are closed.
    tz is the UTC offset as an int number of hours (e.g. 3 for UTC+3), a
    datetime.timedelta, or a tzinfo with a fixed offset.
    '''

    def __init__(self, hours: Mapping[int, tuple[time, time]], tz: Union[int, timedelta, tzinfo]) -> None:
        '''Validate the hours mapping and time zone, then store normalized values.'''
        offset = _offset_from_tz(tz)
        if not isinstance(hours, Mapping):
            raise TypeError('hours must be a mapping of weekday to (open, close)')
        normalized: dict[int, tuple[time, time]] = {}
        for weekday, window in hours.items():
            if isinstance(weekday, bool) or not isinstance(weekday, int):
                raise TypeError('weekday keys must be integers')
            if not 0 <= weekday <= 6:
                raise ValueError('weekday keys must be between 0 (Monday) and 6 (Sunday)')
            opens, closes = window
            if not isinstance(opens, time) or not isinstance(closes, time):
                raise TypeError('business hours must be datetime.time values')
            if opens >= closes:
                raise ValueError('opening time must be before closing time')
            normalized[weekday] = (opens, closes)
        self._hours: dict[int, tuple[time, time]] = normalized
        self._offset = offset
        whole_hours = offset % timedelta(hours=1) == timedelta(0)
        self.tz = int(offset // timedelta(hours=1)) if whole_hours else offset

    def business_minutes(self, start: datetime, end: datetime) -> float:
        '''Return the minutes between start and end that fall inside business hours.'''
        start = _normalize_time(start, 'start')
        end = _normalize_time(end, 'end')
        if end <= start:
            return 0.0
        local_start = start + self._offset
        local_end = end + self._offset
        total = timedelta(0)
        day = local_start.date()
        last_day = local_end.date()
        while day <= last_day:
            window = self._hours.get(day.weekday())
            if window is not None:
                open_at = datetime.combine(day, window[0])
                close_at = datetime.combine(day, window[1])
                lo = max(open_at, local_start)
                hi = min(close_at, local_end)
                if hi > lo:
                    total += hi - lo
            day += timedelta(days=1)
        return total.total_seconds() / 60.0


class _Agent:
    '''Agent record holding tier, registration sequence and open-ticket count.'''

    def __init__(self, agent_id: str, tier: int, seq: int) -> None:
        '''Store the agent's id, tier and registration sequence number.'''
        self.agent_id = agent_id
        self.tier = tier
        self.seq = seq
        self.open_count = 0


class _Ticket:
    '''Ticket record holding priority, arrival time, assignment and answer state.'''

    def __init__(self, ticket_id: str, priority: int, arrived_at: datetime, seq: int, agent_id: str) -> None:
        '''Store the ticket fields; the answer state starts empty.'''
        self.ticket_id = ticket_id
        self.priority = priority
        self.arrived_at = arrived_at
        self.seq = seq
        self.agent_id = agent_id
        self.answered_at: Optional[datetime] = None
        self.responded_by: Optional[str] = None


def _least_loaded(candidates: list[_Agent]) -> _Agent:
    '''Pick the candidate with the fewest open tickets, ties by registration order.'''
    return min(candidates, key=lambda agent: (agent.open_count, agent.seq))


class SupportDesk:
    '''Facade wiring agents, tickets, priority ordering, escalation and reporting.

    limits maps each priority (larger number means more urgent) to its
    response-time limit in business minutes.
    '''

    def __init__(self, calendar: BusinessCalendar, limits: Mapping[int, float]) -> None:
        '''Validate the calendar and per-priority limits and create empty state.'''
        if not isinstance(calendar, BusinessCalendar):
            raise TypeError('calendar must be a BusinessCalendar')
        if not isinstance(limits, Mapping):
            raise TypeError('limits must be a mapping of priority to minutes')
        normalized: dict[int, float] = {}
        for priority, minutes in limits.items():
            if isinstance(priority, bool) or not isinstance(priority, int):
                raise TypeError('priority keys must be integers')
            if isinstance(minutes, bool) or not isinstance(minutes, (int, float)):
                raise TypeError('limit values must be numbers of minutes')
            if minutes < 0:
                raise ValueError('limit values must not be negative')
            normalized[priority] = float(minutes)
        self._calendar = calendar
        self._limits = normalized
        self._agents: dict[str, _Agent] = {}
        self._tickets: dict[str, _Ticket] = {}
        self._agent_seq = 0
        self._ticket_seq = 0

    def add_agent(self, agent_id: str, tier: int) -> None:
        '''Register an agent in the given tier; registration order breaks ties.'''
        _require_id(agent_id, 'agent_id')
        if isinstance(tier, bool) or not isinstance(tier, int):
            raise TypeError('tier must be an integer')
        if agent_id in self._agents:
            raise ValueError('agent already registered: ' + agent_id)
        self._agent_seq += 1
        self._agents[agent_id] = _Agent(agent_id, tier, self._agent_seq)

    def add_ticket(self, ticket_id: str, priority: int, arrived_at: datetime) -> None:
        '''Store a ticket and assign it to the least-loaded agent of the lowest tier.'''
        _require_id(ticket_id, 'ticket_id')
        if ticket_id in self._tickets:
            raise ValueError('ticket already exists: ' + ticket_id)
        if priority not in self._limits:
            raise ValueError('no response-time limit configured for priority ' + str(priority))
        arrived_at = _normalize_time(arrived_at, 'arrived_at')
        if not self._agents:
            raise ValueError('no agents registered')
        lowest = min(agent.tier for agent in self._agents.values())
        candidates = [agent for agent in self._agents.values() if agent.tier == lowest]
        agent = _least_loaded(candidates)
        agent.open_count += 1
        self._ticket_seq += 1
        self._tickets[ticket_id] = _Ticket(ticket_id, priority, arrived_at, self._ticket_seq, agent.agent_id)

    def respond(self, ticket_id: str, zaman: datetime) -> None:
        '''Mark a ticket answered at zaman and release the agent's open slot.'''
        ticket = self._get_ticket(ticket_id)
        zaman = _normalize_time(zaman, 'zaman')
        if ticket.answered_at is not None:
            raise ValueError('ticket already answered: ' + ticket_id)
        agent = self._agents[ticket.agent_id]
        agent.open_count -= 1
        ticket.answered_at = zaman
        ticket.responded_by = agent.agent_id

    def assigned_agent(self, ticket_id: str) -> str:
        '''Return the id of the agent currently holding the ticket.'''
        return self._get_ticket(ticket_id).agent_id

    def open_count(self, agent_id: str) -> int:
        '''Return the number of unanswered tickets held by an agent.'''
        if agent_id not in self._agents:
            raise KeyError(agent_id)
        return self._agents[agent_id].open_count

    def ordered_tickets(self) -> list[str]:
        '''Return all ticket ids from highest to lowest priority, ties in arrival order.'''
        return [ticket.ticket_id for ticket in self._sorted_tickets()]

    def find_overdue(self, now: datetime) -> list[str]:
        '''Return unanswered tickets whose business-time elapsed exceeds their limit.'''
        now = _normalize_time(now, 'now')
        overdue: list[str] = []
        for ticket in self._sorted_tickets():
            if ticket.answered_at is not None:
                continue
            elapsed = self._calendar.business_minutes(ticket.arrived_at, now)
            if elapsed > self._limits[ticket.priority]:
                overdue.append(ticket.ticket_id)
        return overdue

    def escalate_overdue(self, now: datetime) -> list[str]:
        '''Move overdue tickets to the least-loaded agent of the next higher tier.

        The original arrival time is kept, so the response clock keeps running.
        Returns the ids of the tickets that were moved.
        '''
        now = _normalize_time(now, 'now')
        escalated: list[str] = []
        for ticket_id in self.find_overdue(now):
            ticket = self._tickets[ticket_id]
            current = self._agents[ticket.agent_id]
            higher = [agent for agent in self._agents.values() if agent.tier > current.tier]
            if not higher:
                continue
            next_tier = min(agent.tier for agent in higher)
            target = _least_loaded([agent for agent in higher if agent.tier == next_tier])
            current.open_count -= 1
            target.open_count += 1
            ticket.agent_id = target.agent_id
            escalated.append(ticket_id)
        return escalated

    def agent_report(self) -> dict[str, dict[str, object]]:
        '''Report handled counts and on-time fractions for every registered agent.

        A ticket counts as handled by the agent that answered it. It is on time when
        its business-time response duration is less than or equal to its limit.
        on_time_ratio is 0.0 when an agent has handled nothing.
        '''
        report: dict[str, dict[str, object]] = {}
        for agent in sorted(self._agents.values(), key=lambda item: item.seq):
            answered = [
                ticket for ticket in self._tickets.values()
                if ticket.answered_at is not None and ticket.responded_by == agent.agent_id
            ]
            handled = len(answered)
            on_time = 0
            for ticket in answered:
                assert ticket.answered_at is not None
                duration = self._calendar.business_minutes(ticket.arrived_at, ticket.answered_at)
                if duration <= self._limits[ticket.priority]:
                    on_time += 1
            ratio = on_time / handled if handled else 0.0
            report[agent.agent_id] = {'handled': handled, 'on_time_ratio': ratio}
        return report

    def _get_ticket(self, ticket_id: str) -> _Ticket:
        '''Return the stored ticket or raise KeyError for an unknown id.'''
        if ticket_id not in self._tickets:
            raise KeyError(ticket_id)
        return self._tickets[ticket_id]

    def _sorted_tickets(self) -> list[_Ticket]:
        '''Return tickets sorted by priority descending, then arrival time, then sequence.'''
        return sorted(self._tickets.values(), key=lambda t: (-t.priority, t.arrived_at, t.seq))


Desk = SupportDesk
