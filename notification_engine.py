from dataclasses import dataclass
from datetime import datetime
from typing import Any, Optional

QUEUED = 'queued'
SENT = 'sent'
DELIVERED = 'delivered'
EXPIRED = 'expired'

_TERMINAL_STATUSES = frozenset({DELIVERED, EXPIRED})


@dataclass
class Notification:
    id: int
    phone_id: str
    message: str
    expires_at: Optional[datetime]
    status: str = QUEUED


class NotificationEngine:
    '''In-memory notification delivery engine with per-phone FIFO ordering.'''

    def __init__(self, clock: Any) -> None:
        if hasattr(clock, 'now') and callable(clock.now):
            self._read_clock = clock.now
        elif callable(clock):
            self._read_clock = clock
        else:
            raise TypeError('clock must be a callable or an object with a now() method')
        self._notifications: dict = {}
        self._queues: dict = {}
        self._online: dict = {}
        self._next_id = 1

    def _now_value(self) -> datetime:
        now = self._read_clock()
        if not isinstance(now, datetime):
            raise TypeError('clock must return a datetime')
        return now

    @staticmethod
    def _ensure_same_kind(value: datetime, now: datetime) -> None:
        if (value.utcoffset() is None) != (now.utcoffset() is None):
            raise ValueError('naive and timezone-aware datetimes cannot be mixed')

    def _get(self, nid: int) -> Notification:
        if nid not in self._notifications:
            raise KeyError(f'unknown notification id: {nid}')
        return self._notifications[nid]

    def _refresh(self, notification: Notification, now: datetime) -> None:
        if notification.status in _TERMINAL_STATUSES or notification.expires_at is None:
            return
        self._ensure_same_kind(notification.expires_at, now)
        if now > notification.expires_at:
            notification.status = EXPIRED

    def submit(self, phone_id: str, message: str, expires_at: Optional[datetime] = None) -> int:
        if not isinstance(phone_id, str):
            raise TypeError('phone_id must be a string')
        if not phone_id:
            raise ValueError('phone_id must not be empty')
        if not isinstance(message, str):
            raise TypeError('message must be a string')
        now = self._now_value()
        if expires_at is not None:
            if not isinstance(expires_at, datetime):
                raise TypeError('expires_at must be a datetime or None')
            self._ensure_same_kind(expires_at, now)
        nid = self._next_id
        self._next_id += 1
        self._notifications[nid] = Notification(nid, phone_id, message, expires_at, QUEUED)
        self._queues.setdefault(phone_id, []).append(nid)
        self._online.setdefault(phone_id, False)
        return nid

    def set_phone_online(self, phone_id: str, online: bool) -> None:
        if not isinstance(phone_id, str):
            raise TypeError('phone_id must be a string')
        if not isinstance(online, bool):
            raise TypeError('online must be a bool')
        self._online[phone_id] = online
        self._queues.setdefault(phone_id, [])

    def due(self) -> list:
        now = self._now_value()
        result: list = []
        for phone_id, queue in self._queues.items():
            if not self._online.get(phone_id, False):
                continue
            while queue:
                notification = self._notifications[queue[0]]
                self._refresh(notification, now)
                if notification.status == EXPIRED:
                    queue.pop(0)
                    continue
                notification.status = SENT
                result.append((notification.id, notification.phone_id, notification.message))
                break
        return result

    def acknowledge(self, nid: int) -> None:
        notification = self._get(nid)
        now = self._now_value()
        self._refresh(notification, now)
        if notification.status in _TERMINAL_STATUSES:
            return
        notification.status = DELIVERED
        self._queues[notification.phone_id] = [
            item for item in self._queues[notification.phone_id] if item != nid
        ]

    def report_failure(self, nid: int) -> None:
        notification = self._get(nid)
        now = self._now_value()
        self._refresh(notification, now)
        if notification.status in _TERMINAL_STATUSES:
            return
        notification.status = QUEUED

    def status(self, nid: int) -> str:
        notification = self._get(nid)
        now = self._now_value()
        self._refresh(notification, now)
        return notification.status
