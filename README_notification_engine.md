# Notification Delivery Engine

A pure-Python, standard-library engine that delivers notifications to phones.

## Overview

The engine lives in `notification_engine.py` as the class `NotificationEngine`.

- Each phone receives its notifications in submission order, one undelivered notification at a time.
- A notification that is sent but not acknowledged is offered again on later `due()` calls, with no retry limit, until it is acknowledged or expires.
- Offline phones keep their queue. The caller reports phone state with `set_phone_online`.
- Each notification has an optional absolute expiry time. A notification without one never expires. A notification is expired only when the current time is strictly after `expires_at`.
- Statuses are `queued`, `sent`, `delivered` and `expired`, and can be read with `status(id)`.

## Usage

```python
from datetime import datetime
from notification_engine import NotificationEngine

now = datetime(2026, 6, 1, 12, 0)
engine = NotificationEngine(lambda: now)
nid = engine.submit('phone-1', 'Hello', datetime(2026, 6, 1, 13, 0))
engine.set_phone_online('phone-1', True)
for notification_id, phone_id, message in engine.due():
    pass  # deliver the message to the phone
engine.acknowledge(nid)
```

The clock may be a callable returning a `datetime`, or an object with a `now()` method. Naive and timezone-aware datetimes cannot be mixed; a mismatch raises `ValueError`.

## Methods

- `submit(phone_id, message, expires_at=None)` returns the integer notification id.
- `set_phone_online(phone_id, online)` sets the phone's state.
- `due()` returns a list of `(id, phone_id, message)` tuples, at most one per online phone.
- `acknowledge(nid)` marks the notification as `delivered`.
- `report_failure(nid)` returns the notification to `queued`.
- `status(nid)` returns the current status.

An unknown id raises `KeyError`. Acknowledging or reporting a failure for a notification that is already delivered or expired has no effect.
