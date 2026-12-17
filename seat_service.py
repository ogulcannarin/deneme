from typing import Any


class TicketService:
    def __init__(self) -> None:
        self._events: dict[int, dict[str, Any]] = {}
        self._next_id: int = 1

    def create_event(self, name: str, capacity: int) -> int:
        if not isinstance(name, str) or not name.strip():
            raise ValueError('event name must be a non-empty string')
        if not isinstance(capacity, int) or isinstance(capacity, bool) or capacity < 1:
            raise ValueError('capacity must be an integer of at least 1')
        event_id = self._next_id
        self._events[event_id] = {'name': name, 'capacity': capacity, 'attendees': []}
        self._next_id += 1
        return event_id

    def _get(self, event_id: int) -> dict[str, Any]:
        event = self._events.get(event_id)
        if event is None:
            raise KeyError(event_id)
        return event

    def book(self, event_id: int, person: str) -> None:
        event = self._get(event_id)
        if not isinstance(person, str) or not person.strip():
            raise ValueError('person must be a non-empty string')
        attendees: list[str] = event['attendees']
        if person in attendees:
            raise ValueError('person is already booked for this event')
        if len(attendees) >= event['capacity']:
            raise ValueError('event is full')
        attendees.append(person)

    def cancel(self, event_id: int, person: str) -> None:
        event = self._get(event_id)
        attendees: list[str] = event['attendees']
        if person not in attendees:
            raise ValueError('person is not booked for this event')
        event['attendees'] = [p for p in attendees if p != person]

    def info(self, event_id: int) -> dict[str, Any]:
        event = self._get(event_id)
        attendees: list[str] = list(event['attendees'])
        return {
            'name': event['name'],
            'capacity': event['capacity'],
            'remaining': event['capacity'] - len(attendees),
            'attendees': attendees,
        }
