# Event tickets

Standard-library Python module for an in-memory event ticket service.

## Files

- event_tickets.py: TicketService with create_event, book, cancel and info. All state lives on the instance.
- event_tickets_http.py: handle(service, method, path, body=None), a stateless dispatcher that maps routes and service errors to (status, dict) responses.

## Routes

- POST /events with {"name", "capacity"} returns 201 with {"id"}.
- POST /events/<id>/bookings with {"person"} returns 201 with {"remaining"}.
- DELETE /events/<id>/bookings/<person> returns 200 with {"remaining"}.
- GET /events/<id> returns 200 with the event info.

Error responses always have the shape {"error": text}.

## Rules

- Event names are stored exactly as given.
- Person names are matched case-sensitively; blank or whitespace-only names are rejected.
- Booking checks the event first, so an unknown event returns 404 even when the person is missing or invalid.