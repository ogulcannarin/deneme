from typing import Any, Optional

from event_tickets import TicketService


def _error(status: int, message: str) -> tuple[int, dict[str, Any]]:
    return status, {'error': message}


def _parse_id(segment: str) -> Optional[int]:
    if segment and segment.isascii() and segment.isdigit():
        return int(segment)
    return None


def _create_event(service: TicketService, body: Any) -> tuple[int, dict[str, Any]]:
    if not isinstance(body, dict):
        return _error(400, 'request body must be a JSON object')
    if 'name' not in body:
        return _error(400, 'missing field: name')
    if 'capacity' not in body:
        return _error(400, 'missing field: capacity')
    name = body['name']
    capacity = body['capacity']
    if not isinstance(name, str):
        return _error(400, 'name must be a string')
    if isinstance(capacity, bool) or not isinstance(capacity, int):
        return _error(400, 'capacity must be an integer')
    try:
        event_id = service.create_event(name, capacity)
    except ValueError as exc:
        return _error(400, str(exc))
    return 201, {'id': event_id}


def _book(service: TicketService, id_text: str, body: Any) -> tuple[int, dict[str, Any]]:
    event_id = _parse_id(id_text)
    if event_id is None:
        return _error(404, 'event not found')
    try:
        service.info(event_id)
    except KeyError:
        return _error(404, 'event not found')
    person = body.get('person') if isinstance(body, dict) else None
    if person is None:
        return _error(409, 'person is required')
    try:
        service.book(event_id, person)
    except KeyError:
        return _error(404, 'event not found')
    except ValueError as exc:
        return _error(409, str(exc))
    remaining = service.info(event_id)['remaining']
    return 201, {'remaining': remaining}


def _cancel(service: TicketService, id_text: str, person: str) -> tuple[int, dict[str, Any]]:
    event_id = _parse_id(id_text)
    if event_id is None or not person:
        return _error(404, 'not found')
    try:
        service.cancel(event_id, person)
    except KeyError:
        return _error(404, 'event not found')
    except ValueError as exc:
        return _error(409, str(exc))
    remaining = service.info(event_id)['remaining']
    return 200, {'remaining': remaining}


def _info(service: TicketService, id_text: str) -> tuple[int, dict[str, Any]]:
    event_id = _parse_id(id_text)
    if event_id is None:
        return _error(404, 'event not found')
    try:
        details = service.info(event_id)
    except KeyError:
        return _error(404, 'event not found')
    return 200, details


def handle(service: TicketService, method: str, path: str, body: Optional[Any] = None) -> tuple[int, dict[str, Any]]:
    if not isinstance(method, str) or not isinstance(path, str) or not path.startswith('/'):
        return _error(404, 'not found')
    segments = path[1:].split('/')
    if method == 'POST' and segments == ['events']:
        return _create_event(service, body)
    if segments and segments[0] == 'events':
        if method == 'POST' and len(segments) == 3 and segments[2] == 'bookings':
            return _book(service, segments[1], body)
        if method == 'DELETE' and len(segments) == 4 and segments[2] == 'bookings':
            return _cancel(service, segments[1], segments[3])
        if method == 'GET' and len(segments) == 2:
            return _info(service, segments[1])
    return _error(404, 'not found')
