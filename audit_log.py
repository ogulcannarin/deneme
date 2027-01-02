import copy
import hashlib
import json
from typing import Any, Dict, List, Optional

_GENESIS = ''


def _digest(now: Any, order_id: Any, old: Any, new: Any, actor: Any, prev: str) -> str:
    payload = json.dumps(
        [now, order_id, old, new, actor, prev],
        ensure_ascii=True,
        separators=(',', ':'),
    )
    return hashlib.sha256(payload.encode('utf-8')).hexdigest()


class AuditLog:
    def __init__(self) -> None:
        self._records: List[Dict[str, Any]] = []

    def append(self, now: int, order_id: str, old: str, new: str, actor: str) -> None:
        prev = self._records[-1]['hash'] if self._records else _GENESIS
        digest = _digest(now, order_id, old, new, actor, prev)
        self._records.append({
            'now': now,
            'order_id': order_id,
            'old': old,
            'new': new,
            'actor': actor,
            'hash': digest,
        })

    def entries(self) -> List[Dict[str, Any]]:
        return copy.deepcopy(self._records)

    def verify(self, entries: Optional[List[Dict[str, Any]]] = None) -> Optional[int]:
        source = self._records if entries is None else list(entries)
        prev = _GENESIS
        for index, entry in enumerate(source):
            try:
                expected = _digest(
                    entry['now'],
                    entry['order_id'],
                    entry['old'],
                    entry['new'],
                    entry['actor'],
                    prev,
                )
                stored = entry['hash']
            except (KeyError, TypeError, ValueError):
                return index
            if stored != expected:
                return index
            prev = stored
        return None
