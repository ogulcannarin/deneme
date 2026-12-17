from typing import Any, Dict, List, Optional, Set, Tuple

_HOLD_SECONDS = 900


class InsufficientStock(ValueError):
    pass


def _is_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


class Stock:
    def __init__(self) -> None:
        self._lots: Dict[Tuple[str, str], Dict[str, int]] = {}
        self._skus: Set[str] = set()
        self._reservations: List[Dict[str, Any]] = []
        self._clock: Optional[int] = None

    def _observe(self, now: int) -> None:
        if self._clock is None or now > self._clock:
            self._clock = now
        self._sweep()

    def _sweep(self) -> None:
        if self._clock is None:
            return
        for res in self._reservations:
            if res['confirmed'] or res['dropped']:
                continue
            if self._clock >= res['placed_at'] + _HOLD_SECONDS:
                res['dropped'] = True

    def _reserved_on(self, sku: str, lot: str) -> int:
        total = 0
        for res in self._reservations:
            if not res['dropped'] and res['sku'] == sku and res['lot'] == lot:
                total += res['qty']
        return total

    def receive(self, sku: str, qty: int, lot: str, expires_at: int) -> None:
        if not _is_int(qty) or qty < 1:
            raise ValueError('qty must be at least 1')
        if not _is_int(expires_at):
            raise ValueError('expires_at must be an integer')
        key = (sku, lot)
        existing = self._lots.get(key)
        if existing is None:
            self._lots[key] = {'expires_at': expires_at, 'qty': qty}
        else:
            if existing['expires_at'] != expires_at:
                raise ValueError('lot already exists with a different expiry')
            existing['qty'] += qty
        self._skus.add(sku)

    def available(self, sku: str, now: int) -> int:
        self._observe(now)
        total = 0
        for (lot_sku, lot_name), lot in self._lots.items():
            if lot_sku != sku or lot['expires_at'] <= now:
                continue
            total += lot['qty'] - self._reserved_on(sku, lot_name)
        return total

    def skus(self) -> List[str]:
        return sorted(self._skus)

    def reserve(self, order_id: str, sku: str, qty: int, now: int) -> None:
        if not _is_int(qty) or qty < 1:
            raise ValueError('qty must be at least 1')
        self._observe(now)
        candidates: List[Tuple[int, str]] = []
        for (lot_sku, lot_name), lot in self._lots.items():
            if lot_sku == sku and lot['expires_at'] > now:
                candidates.append((lot['expires_at'], lot_name))
        candidates.sort()
        plan: List[Tuple[str, int]] = []
        remaining = qty
        for _expires_at, lot_name in candidates:
            free = self._lots[(sku, lot_name)]['qty'] - self._reserved_on(sku, lot_name)
            if free <= 0:
                continue
            take = min(free, remaining)
            plan.append((lot_name, take))
            remaining -= take
            if remaining == 0:
                break
        if remaining > 0:
            raise InsufficientStock('not enough stock for ' + sku)
        for lot_name, take in plan:
            self._reservations.append({
                'order_id': order_id,
                'sku': sku,
                'lot': lot_name,
                'qty': take,
                'placed_at': now,
                'confirmed': False,
                'dropped': False,
            })

    def confirm(self, order_id: str, now: int) -> bool:
        self._observe(now)
        recs = [res for res in self._reservations if res['order_id'] == order_id]
        if not recs or any(res['dropped'] for res in recs):
            return False
        for res in recs:
            res['confirmed'] = True
        return True

    def release(self, order_id: str) -> bool:
        self._sweep()
        recs = [res for res in self._reservations if res['order_id'] == order_id]
        if not recs:
            return False
        live = any(not res['dropped'] for res in recs)
        self._reservations = [res for res in self._reservations if res['order_id'] != order_id]
        return live
