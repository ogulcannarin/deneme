'''In-memory blood bank: donation lots, request queue, allocation and low-stock alerts.'''

from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional, Tuple

VALID_GROUPS: Tuple[str, ...] = ('A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-')
_VALID_TEXT: str = ', '.join(VALID_GROUPS)

# Recipient group -> donor groups it may receive (standard ABO/Rh red-cell table).
COMPATIBLE_DONORS: Dict[str, frozenset] = {
    'O-': frozenset({'O-'}),
    'O+': frozenset({'O-', 'O+'}),
    'A-': frozenset({'O-', 'A-'}),
    'A+': frozenset({'O-', 'O+', 'A-', 'A+'}),
    'B-': frozenset({'O-', 'B-'}),
    'B+': frozenset({'O-', 'O+', 'B-', 'B+'}),
    'AB-': frozenset({'O-', 'A-', 'B-', 'AB-'}),
    'AB+': frozenset(VALID_GROUPS),
}


def _validate_group(group: object) -> str:
    if not isinstance(group, str) or group not in COMPATIBLE_DONORS:
        raise ValueError('invalid blood group: ' + repr(group) + '; valid: ' + _VALID_TEXT)
    return group


def _validate_date(value: object, name: str) -> date:
    if not isinstance(value, date):
        raise ValueError(name + ' must be a date object')
    return value


def _validate_units(units: object) -> int:
    if isinstance(units, bool) or not isinstance(units, int) or units <= 0:
        raise ValueError('units must be a positive integer')
    return units


def _is_usable(expiry: date, today: date) -> bool:
    # Single rule for the expiry boundary: a unit is usable through its expiry day.
    return expiry >= today


class _Lot:
    def __init__(self, group: str, expiry: date, units: int) -> None:
        self.group = group
        self.expiry = expiry
        self.units = units


class _Request:
    def __init__(self, request_id: int, hospital: str, group: str, units: int, urgent: bool) -> None:
        self.request_id = request_id
        self.hospital = hospital
        self.group = group
        self.remaining = units
        self.urgent = urgent


class BloodBank:
    def __init__(self) -> None:
        self._lots: List[_Lot] = []
        self._pending: List[_Request] = []
        self._thresholds: Dict[str, int] = {}
        self._next_request_id: int = 1

    def add_donation(self, group: str, expiry: date, units: int) -> None:
        g = _validate_group(group)
        exp = _validate_date(expiry, 'expiry')
        count = _validate_units(units)
        self._lots.append(_Lot(g, exp, count))

    def stock(self, group: str, today: date) -> int:
        g = _validate_group(group)
        day = _validate_date(today, 'today')
        total = 0
        for lot in self._lots:
            if lot.group == g and _is_usable(lot.expiry, day):
                total += lot.units
        return total

    def request(self, hospital: str, group: str, units: int, urgent: bool = False) -> int:
        if not isinstance(hospital, str) or not hospital.strip():
            raise ValueError('hospital must be a non-empty string')
        g = _validate_group(group)
        count = _validate_units(units)
        request_id = self._next_request_id
        self._next_request_id += 1
        self._pending.append(_Request(request_id, hospital, g, count, bool(urgent)))
        return request_id

    def process(self, today: date) -> List[Tuple[int, str, str, str, int]]:
        day = _validate_date(today, 'today')
        ordered = sorted(self._pending, key=lambda r: (not r.urgent, r.request_id))
        records: List[Tuple[int, str, str, str, int]] = []
        finished: set = set()
        for req in ordered:
            donors = COMPATIBLE_DONORS[req.group]
            candidates = [
                lot for lot in self._lots
                if lot.group in donors and lot.units > 0 and _is_usable(lot.expiry, day)
            ]
            candidates.sort(key=lambda lot: lot.expiry)
            taken: Dict[str, int] = {}
            for lot in candidates:
                if req.remaining == 0:
                    break
                amount = min(lot.units, req.remaining)
                lot.units -= amount
                req.remaining -= amount
                taken[lot.group] = taken.get(lot.group, 0) + amount
            for donor, served in taken.items():
                records.append((req.request_id, req.hospital, req.group, donor, served))
            if req.remaining == 0:
                finished.add(req.request_id)
        self._pending = [r for r in self._pending if r.request_id not in finished]
        return records

    def set_low_stock_threshold(self, group: str, threshold: int) -> None:
        g = _validate_group(group)
        if isinstance(threshold, bool) or not isinstance(threshold, int) or threshold < 0:
            raise ValueError('threshold must be a non-negative integer')
        self._thresholds[g] = threshold

    def low_stock_alerts(self, today: date) -> List[str]:
        day = _validate_date(today, 'today')
        alerts: List[str] = []
        for group in VALID_GROUPS:
            threshold: Optional[int] = self._thresholds.get(group)
            if threshold is None or threshold <= 0:
                continue
            count = self.stock(group, day)
            if count < threshold:
                alerts.append('LOW STOCK: ' + group + ' has ' + str(count) + ' units, threshold ' + str(threshold))
        return alerts
