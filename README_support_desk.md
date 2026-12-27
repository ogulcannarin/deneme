# Support Desk

A pure-Python, in-memory customer support ticket desk, implemented in support_desk.py.

## Components

- BusinessCalendar(hours, tz): weekly business windows keyed by weekday (0=Monday, missing days are closed) with a whole-hour UTC offset. business_minutes(start, end) counts only the minutes inside business hours.
- SupportDesk(calendar, limits): facade (also exported as Desk). limits maps each priority to a response-time limit in business minutes; a larger priority number is more urgent.

## Behaviour

- add_agent(agent_id, tier) registers an agent. add_ticket(ticket_id, priority, arrived_at) assigns the ticket to the least-loaded agent of the lowest tier; ties go to the earliest registered agent.
- ordered_tickets() lists ticket ids from highest to lowest priority, with arrival time and insertion order as tie-breaks.
- respond(ticket_id, zaman) closes the ticket and releases the agent's open slot.
- find_overdue(now) returns unanswered tickets whose business-time elapsed time is strictly greater than the limit.
- escalate_overdue(now) moves overdue tickets to the least-loaded agent of the next higher tier. The arrival time is kept, so the response clock does not restart.
- agent_report() returns {agent_id: {'handled': int, 'on_time_ratio': float}}, where on_time_ratio is a fraction (for example 0.5) of handled tickets answered within the limit.

All times are naive datetimes supplied by the caller. Only the Python standard library is used.
