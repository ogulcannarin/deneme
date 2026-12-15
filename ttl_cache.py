from collections import OrderedDict
from typing import Any, Hashable


class TTLCache:
    """LRU cache whose entries expire after ttl time units.

    Time is supplied by the caller through the ``now`` argument.
    An entry written at time ``w`` is alive while ``now - w < ttl``.
    """

    def __init__(self, capacity: int, ttl: int) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if ttl < 1:
            raise ValueError("ttl must be >= 1")
        self.capacity: int = capacity
        self.ttl: int = ttl
        # key -> (value, written_at); order runs from least to most recently used.
        self._store: OrderedDict[Hashable, tuple[Any, int]] = OrderedDict()

    def _is_expired(self, written_at: int, now: int) -> bool:
        return now - written_at >= self.ttl

    def _purge_expired(self, now: int) -> None:
        expired_keys = [
            key
            for key, (_, written_at) in self._store.items()
            if self._is_expired(written_at, now)
        ]
        for key in expired_keys:
            del self._store[key]

    def put(self, key: Hashable, value: Any, now: int) -> None:
        """Store value under key at time now, refreshing it if the key exists."""
        if key in self._store:
            self._store[key] = (value, now)
            self._store.move_to_end(key)
            return
        if len(self._store) >= self.capacity:
            self._purge_expired(now)
        while len(self._store) >= self.capacity:
            self._store.popitem(last=False)
        self._store[key] = (value, now)

    def get(self, key: Hashable, now: int) -> Any:
        """Return the live value for key, marking it as most recently used.

        Raises KeyError if the key is absent or expired; expired entries are removed.
        """
        try:
            value, written_at = self._store[key]
        except KeyError:
            raise KeyError(key) from None
        if self._is_expired(written_at, now):
            del self._store[key]
            raise KeyError(key)
        self._store.move_to_end(key)
        return value
