"""Capacity-limited LRU cache with per-entry time-to-live (TTL) in seconds.

The clock is injectable so that expiry can be controlled deterministically.
"""

import time
from collections import OrderedDict
from typing import Any, Callable, Dict, Optional, Tuple


class LRUCache:
    """A least-recently-used cache with optional per-entry expiry.

    Entries are stored as ``key -> (value, expires_at)`` in an OrderedDict whose
    order reflects recency: the first item is the least recently used one.
    An entry is expired when ``clock() >= expires_at``. Expired entries behave
    as absent and are removed lazily.
    """

    def __init__(self, capacity: int, clock: Callable[[], float] = time.monotonic) -> None:
        """Create a cache.

        Args:
            capacity: Maximum number of live entries kept in the cache.
            clock: Zero-argument callable returning the current time in seconds.
        """
        self._capacity: int = capacity
        self._clock: Callable[[], float] = clock
        self._data: "OrderedDict[Any, Tuple[Any, Optional[float]]]" = OrderedDict()
        self._hits: int = 0
        self._misses: int = 0

    @staticmethod
    def _is_expired(expires_at: Optional[float], now: float) -> bool:
        """Return True when an entry with the given expiry is expired at ``now``."""
        return expires_at is not None and now >= expires_at

    def _purge_expired(self, now: float) -> None:
        """Remove every expired entry from the cache."""
        expired_keys = [
            key for key, (_, expires_at) in self._data.items()
            if self._is_expired(expires_at, now)
        ]
        for key in expired_keys:
            del self._data[key]

    def put(self, key: Any, value: Any, ttl: Optional[float] = None) -> None:
        """Insert or replace an entry.

        An existing key gets the new value and the new expiry (None when ttl is
        omitted, meaning no expiry) and becomes the most recently used entry.
        Expired entries are purged before live entries are evicted by LRU order.

        Args:
            key: Cache key.
            value: Value to store.
            ttl: Lifetime in seconds from now, or None for no expiry.
        """
        now = self._clock()
        expires_at: Optional[float] = None if ttl is None else now + ttl
        self._data[key] = (value, expires_at)
        self._data.move_to_end(key)

        self._purge_expired(now)

        while len(self._data) > self._capacity:
            self._data.popitem(last=False)

    def get(self, key: Any, default: Any = None) -> Any:
        """Return the live value for ``key`` or ``default``.

        A live hit updates recency and the hit counter. A missing key, or an
        expired key (which is also removed), counts as a miss.

        Args:
            key: Cache key to look up.
            default: Value returned when the key is absent or expired.
        """
        if key not in self._data:
            self._misses += 1
            return default

        value, expires_at = self._data[key]
        if self._is_expired(expires_at, self._clock()):
            del self._data[key]
            self._misses += 1
            return default

        self._data.move_to_end(key)
        self._hits += 1
        return value

    def delete(self, key: Any) -> None:
        """Remove ``key`` from the cache if present. Missing keys are ignored."""
        self._data.pop(key, None)

    def stats(self) -> Dict[str, int]:
        """Return the current hit and miss counts."""
        return {"hits": self._hits, "misses": self._misses}
