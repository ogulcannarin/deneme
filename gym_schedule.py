from datetime import date, timedelta
from typing import Optional

NO_SHOW_BLOCK_DAYS = 7


class _Session:
    def __init__(self, class_name: str, on: date, capacity: int) -> None:
        self.class_name = class_name
        self.on = on
        self.capacity = capacity
        self.bookings: list[str] = []
        self.waitlist: list[str] = []


class GymSchedule:
    def __init__(self) -> None:
        self._sessions: dict[tuple[str, date], _Session] = {}
        self._no_shows: dict[str, list[date]] = {}

    def add_session(self, class_name: str, on: date, capacity: int) -> None:
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity <= 0:
            raise ValueError('capacity must be a positive integer')
        key = (class_name, on)
        if key in self._sessions:
            raise ValueError('session already exists')
        self._sessions[key] = _Session(class_name, on, capacity)

    def book(self, member_id: str, class_name: str, on: date, requested_on: date) -> str:
        session = self._get_session(class_name, on)
        if self._is_blocked(member_id, requested_on):
            raise PermissionError('member is blocked from booking after a no-show')
        if member_id in session.bookings or member_id in session.waitlist:
            raise ValueError('member already booked or waitlisted for this session')
        if len(session.bookings) < session.capacity:
            session.bookings.append(member_id)
            return 'booked'
        session.waitlist.append(member_id)
        return 'waitlisted'

    def cancel(self, member_id: str, class_name: str, on: date) -> None:
        session = self._get_session(class_name, on)
        if member_id in session.bookings:
            session.bookings = [m for m in session.bookings if m != member_id]
            while session.waitlist and len(session.bookings) < session.capacity:
                session.bookings.append(session.waitlist[0])
                session.waitlist = session.waitlist[1:]
        elif member_id in session.waitlist:
            session.waitlist = [m for m in session.waitlist if m != member_id]
        else:
            raise ValueError('member is not booked or waitlisted for this session')

    def record_no_show(self, member_id: str, class_name: str, on: date, notified_in_advance: bool) -> None:
        if notified_in_advance:
            return
        self._no_shows.setdefault(member_id, []).append(on)

    def bookings(self, class_name: str, on: date) -> list[str]:
        return list(self._get_session(class_name, on).bookings)

    def waitlist(self, class_name: str, on: date) -> list[str]:
        return list(self._get_session(class_name, on).waitlist)

    def _get_session(self, class_name: str, on: date) -> _Session:
        session: Optional[_Session] = self._sessions.get((class_name, on))
        if session is None:
            raise KeyError('unknown session')
        return session

    def _is_blocked(self, member_id: str, requested_on: date) -> bool:
        block = timedelta(days=NO_SHOW_BLOCK_DAYS)
        for no_show_on in self._no_shows.get(member_id, []):
            if no_show_on <= requested_on < no_show_on + block:
                return True
        return False
