"""Day-based monthly subscription billing model with no real clock."""

from typing import Optional


BILLING_PERIOD = 30
RETRY_LIMIT = 3


def _is_plain_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class Subscription:
    """Models one customer's subscription, advanced explicitly day by day."""

    def __init__(self, price: int, start_day: int, trial_days: int = 0) -> None:
        if not _is_plain_int(price) or price <= 0:
            raise ValueError("price must be a positive int")
        if not _is_plain_int(trial_days) or trial_days < 0:
            raise ValueError("trial_days must be a non-negative int")
        if not _is_plain_int(start_day):
            raise ValueError("start_day must be an int")

        self._price: int = price
        self._status: str = "trialing" if trial_days > 0 else "active"
        self._card_valid: bool = True
        self._charges: list[tuple[int, int]] = []
        self._next_billing_day: Optional[int] = start_day + trial_days
        self._retry_base: Optional[int] = None
        self._retry_count: int = 0
        self._pending_cancel: bool = False
        self._last_day: Optional[int] = start_day - 1

        self._process_through(start_day)

    @property
    def status(self) -> str:
        return self._status

    def set_card_valid(self, ok: bool) -> None:
        self._card_valid = bool(ok)

    def advance_to(self, day: int) -> None:
        if not _is_plain_int(day):
            raise ValueError("day must be an int")
        if self._last_day is not None and day < self._last_day:
            raise ValueError("day is before the last processed day")
        self._process_through(day)

    def cancel(self) -> None:
        if self._status == "cancelled" or self._pending_cancel:
            raise ValueError("subscription is already cancelled or cancellation is pending")
        if self._status in ("trialing", "past_due"):
            self._status = "cancelled"
            self._next_billing_day = None
        else:
            self._pending_cancel = True

    def charges(self) -> list[tuple[int, int]]:
        return list(self._charges)

    def next_billing_day(self) -> Optional[int]:
        if self._status == "cancelled":
            return None
        return self._next_billing_day

    def _process_through(self, day: int) -> None:
        start = self._last_day + 1 if self._last_day is not None else day
        for current in range(start, day + 1):
            self._process_day(current)
        if self._last_day is None or day > self._last_day:
            self._last_day = day

    def _process_day(self, day: int) -> None:
        if self._status == "cancelled":
            return
        if self._status == "past_due":
            self._process_retry(day)
            return
        if day != self._next_billing_day:
            return
        self._process_billing(day)

    def _process_billing(self, day: int) -> None:
        if self._pending_cancel:
            self._pending_cancel = False
            self._status = "cancelled"
            self._next_billing_day = None
            return
        if self._card_valid:
            self._charges.append((day, self._price))
            self._status = "active"
            self._next_billing_day = day + BILLING_PERIOD
        else:
            self._status = "past_due"
            self._retry_base = day
            self._retry_count = 0

    def _process_retry(self, day: int) -> None:
        if self._card_valid:
            self._charges.append((day, self._price))
            self._status = "active"
            self._retry_count = 0
            self._next_billing_day = self._retry_base + BILLING_PERIOD
            return
        self._retry_count += 1
        if self._retry_count >= RETRY_LIMIT:
            self._status = "cancelled"
            self._next_billing_day = None
