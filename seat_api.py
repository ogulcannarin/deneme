from typing import Any

from seat_service import TicketService


def _error(status: int, text: str) -> tuple[int, dict[str, Any]]:
    return status, {'error': text}


def _parse_event_id(segment: str) -> int | None:
    if not segment.isascii() or not segment.isdigit():
        return None
    return int(segment)


def _event_exists(service: TicketService, event_id: int) -> bool:
    try:
        service.info(event_id)
    except KeyError:
        return False
    return True


def _create_event(service: TicketService, body: dict[str, Any] | None) -> tuple[int, dict[str, Any]]:
    if not isinstance(body, dict):
        return _error(400, 'request body is required')
    if 'name' not in body or 'capacity' not in body:
        return _error(400, 'name and capacity are required')
    try:
        event_id = service.create_event(body['name'], body['capacity'])
    except ValueError as exc:
        return _error(400, str(exc))
    return 201, {'id': event_id}


def _book(service: TicketService, event_text: str, body: dict[str, Any] | None) -> tuple[int, dict[str, Any]]:
    event_id = _parse_event_id(event_text)
    if event_id is None or not _event_exists(service, event_id):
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
    return 201, {'remaining': service.info(event_id)['remaining']}


def _cancel(service: TicketService, event_text: str, person: str) -> tuple[int, dict[str, Any]]:
    event_id = _parse_event_id(event_text)
    if event_id is None or not _event_exists(service, event_id):
        return _error(404, 'event not found')
    try:
        service.cancel(event_id, person)
    except KeyError:
        return _error(404, 'event not found')
    except ValueError as exc:
        return _error(409, str(exc))
    return 200, {'remaining': service.info(event_id)['remaining']}


def _get_event(service: TicketService, event_text: str) -> tuple[int, dict[str, Any]]:
    event_id = _parse_event_id(event_text)
    if event_id is None:
        return _error(404, 'event not found')
    try:
        return 200, service.info(event_id)
    except KeyError:
        return _error(404, 'event not found')


def handle(
    service: TicketService,
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
) -> tuple[int, dict[str, Any]]:
    verb = method.upper() if isinstance(method, str) else ''
    if not isinstance(path, str) or not path.startswith('/'):
        return _error(404, 'route not found')
    parts = path[1:].split('/')

    if parts == ['events'] and verb == 'POST':
        return _create_event(service, body)
    if len(parts) == 2 and parts[0] == 'events' and verb == 'GET':
        return _get_event(service, parts[1])
    if len(parts) == 3 and parts[0] == 'events' and parts[2] == 'bookings' and verb == 'POST':
        return _book(service, parts[1], body)
    if len(parts) == 4 and parts[0] == 'events' and parts[2] == 'bookings' and verb == 'DELETE':
        return _cancel(service, parts[1], parts[3])
    return _error(404, 'route not found')
