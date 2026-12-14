"""Dependency-free order state machine.

An Order holds a current state and an append-only transition history. Allowed
moves are defined by the TRANSITIONS table; any other move raises
InvalidTransitionError (a ValueError subclass) and leaves the order untouched.
Timestamps come from an injectable zero-argument clock callable that returns a
timezone-aware datetime.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Callable, Optional

__all__ = [
    "CREATED",
    "PAID",
    "SHIPPED",
    "DELIVERED",
    "CANCELLED",
    "REFUNDED",
    "STATES",
    "TRANSITIONS",
    "InvalidTransitionError",
    "HistoryRecord",
    "utc_now",
    "Order",
    "OrderRepository",
]

CREATED = "created"
PAID = "paid"
SHIPPED = "shipped"
DELIVERED = "delivered"
CANCELLED = "cancelled"
REFUNDED = "refunded"

STATES: tuple[str, ...] = (CREATED, PAID, SHIPPED, DELIVERED, CANCELLED, REFUNDED)

# Exactly the six permitted edges. Terminal states map to an empty tuple, so
# every target (including the current state) is rejected for them.
# A tuple is used instead of a frozenset so membership tests never fail on
# unhashable inputs.
TRANSITIONS: dict[str, tuple[str, ...]] = {
    CREATED: (PAID, CANCELLED),
    PAID: (SHIPPED, REFUNDED),
    SHIPPED: (DELIVERED,),
    DELIVERED: (REFUNDED,),
    CANCELLED: (),
    REFUNDED: (),
}


class InvalidTransitionError(ValueError):
    """Raised when a transition is not permitted from the current state."""

    def __init__(self, from_state: object, to_state: object) -> None:
        self.from_state = from_state
        self.to_state = to_state
        super().__init__(
            f"cannot transition from '{from_state}' to '{to_state}'"
        )


def utc_now() -> datetime:
    """Return the current time as a timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


@dataclass(frozen=True)
class HistoryRecord:
    """A single successful state transition."""

    from_state: str
    to_state: str
    timestamp: datetime
    note: Optional[str] = None


class Order:
    """An order with a lifecycle state and transition history."""

    def __init__(
        self,
        order_id: str,
        clock: Callable[[], datetime] = utc_now,
    ) -> None:
        """Create an order in the 'created' state with an empty history.

        Args:
            order_id: Identifier of the order.
            clock: Zero-argument callable returning the timestamp for each
                transition. Defaults to a UTC-aware datetime function.
        """
        if not callable(clock):
            raise TypeError("clock must be a zero-argument callable")
        self.order_id = order_id
        self._clock = clock
        self.state: str = CREATED
        self.history: list[HistoryRecord] = []

    def transition(self, new_state: str, note: Optional[str] = None) -> None:
        """Move the order to ``new_state`` if the transition is allowed.

        Validation happens before any mutation. On failure, the state and the
        history are left unchanged and InvalidTransitionError is raised.

        Args:
            new_state: Target state name.
            note: Optional free-text description stored with the history record.

        Raises:
            InvalidTransitionError: If the transition is not permitted.
        """
        previous_state = self.state
        allowed = TRANSITIONS.get(previous_state, ())
        if new_state not in allowed:
            raise InvalidTransitionError(previous_state, new_state)

        timestamp = self._clock()
        record = HistoryRecord(
            from_state=previous_state,
            to_state=new_state,
            timestamp=timestamp,
            note=note,
        )
        self.state = new_state
        self.history.append(record)


class OrderRepository:
    """In-memory collection of orders kept in insertion order."""

    def __init__(self) -> None:
        self._orders: list[Order] = []

    def add(self, order: Order) -> None:
        """Add an order to the repository."""
        self._orders.append(order)

    def list_by_state(self, state: str) -> list[Order]:
        """Return orders currently in ``state``, in insertion order."""
        return [order for order in self._orders if order.state == state]
