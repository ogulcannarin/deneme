from typing import Any


class TicketService:
    def __init__(self) -> None:
        self._events: dict[int, dict[str, Any]] = {}
        self._next_id: int = 1

    def _get_event(self, event_id: int) -> dict[str, Any]:
        if isinstance(event_id, bool) or not isinstance(event_id, int):
            raise KeyError(event_id)
        if event_id not in self._events:
            raise KeyError(event_id)
        return self._events[event_id]

    def create_event(self, name: str, capacity: int) -> int:
        if not isinstance(name, str) or not name.strip():
            raise ValueError('event name must not be blank')
        if isinstance(capacity, bool) or not isinstance(capacity, int) or capacity < 1:
            raise ValueError('capacity must be an integer >= 1')
        event_id = self._next_id
        self._events[event_id] = {'name': name, 'capacity': capacity, 'attendees': []}
        self._next_id += 1
        return event_id

    def book(self, event_id: int, person: str) -> None:
        event = self._get_event(event_id)
        if not isinstance(person, str) or not person.strip():
            raise ValueError('person must not be blank')
        attendees: list[str] = event['attendees']
        if person in attendees:
            raise ValueError('person is already booked for this event')
        if len(attendees) >= event['capacity']:
            raise ValueError('event is full')
        attendees.append(person)

    def cancel(self, event_id: int, person: str) -> None:
        event = self._get_event(event_id)
        attendees: list[str] = event['attendees']
        if not isinstance(person, str) or person not in attendees:
            raise ValueError('person is not booked for this event')
        del attendees[attendees.index(person)]

    def info(self, event_id: int) -> dict[str, Any]:
        event = self._get_event(event_id)
        attendees: list[str] = event['attendees']
        return {
            'name': event['name'],
            'capacity': event['capacity'],
            'remaining': event['capacity'] - len(attendees),
            'attendees': list(attendees),
        }
