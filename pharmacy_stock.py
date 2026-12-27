from dataclasses import dataclass, field
from datetime import date, timedelta


@dataclass
class _Batch:
    batch: str
    expiry: date
    quantity: int


@dataclass
class _Medicine:
    name: str
    active_ingredient: str
    low_stock_threshold: int
    batches: list[_Batch] = field(default_factory=list)


def _clean_text(value: object, label: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f'{label} must be a string')
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f'{label} must not be empty')
    return cleaned


def _normalize_ingredient(value: object) -> str:
    cleaned = _clean_text(value, 'active_ingredient')
    return ' '.join(cleaned.casefold().split())


def _check_positive_int(value: object, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise ValueError(f'{label} must be a positive integer')


def _check_non_negative_int(value: object, label: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f'{label} must be a non-negative integer')


class Pharmacy:
    def __init__(self) -> None:
        self._medicines: dict[str, _Medicine] = {}
        self._last_supply: dict[tuple[str, str], tuple[date, int]] = {}

    def add_stock(
        self,
        medicine: str,
        batch: str,
        expiry: date,
        quantity: int,
        low_stock_threshold: int,
        active_ingredient: str,
    ) -> None:
        name = _clean_text(medicine, 'medicine')
        batch_id = _clean_text(batch, 'batch')
        ingredient = _normalize_ingredient(active_ingredient)
        if not isinstance(expiry, date):
            raise ValueError('expiry must be a date')
        _check_positive_int(quantity, 'quantity')
        _check_non_negative_int(low_stock_threshold, 'low_stock_threshold')

        existing = self._medicines.get(name)
        if existing is None:
            existing = _Medicine(
                name=name,
                active_ingredient=ingredient,
                low_stock_threshold=low_stock_threshold,
            )
            self._medicines[name] = existing
        elif existing.active_ingredient != ingredient:
            raise ValueError('medicine already stocked with a different active ingredient')
        existing.low_stock_threshold = low_stock_threshold

        for item in existing.batches:
            if item.batch == batch_id and item.expiry == expiry:
                item.quantity += quantity
                return
        existing.batches.append(_Batch(batch=batch_id, expiry=expiry, quantity=quantity))

    def dispense(
        self,
        patient_id: str,
        medicine: str,
        quantity: int,
        days_supplied: int,
        today: date,
    ) -> list[tuple[str, date, int]]:
        patient = _clean_text(patient_id, 'patient_id')
        name = _clean_text(medicine, 'medicine')
        _check_positive_int(quantity, 'quantity')
        _check_positive_int(days_supplied, 'days_supplied')
        if not isinstance(today, date):
            raise ValueError('today must be a date')

        last = self._last_supply.get((patient, name))
        if last is not None:
            last_start, last_days = last
            available_on = last_start + timedelta(days=last_days)
            if today < available_on:
                raise ValueError('medicine was already supplied and the supply period has not ended')

        med = self._medicines.get(name)
        if med is None:
            raise ValueError('medicine is not in stock')

        valid = self._valid_batches(med, today)
        total = sum(item.quantity for item in valid)
        if total < quantity:
            raise ValueError('not enough valid stock for requested quantity')

        plan: list[tuple[_Batch, int]] = []
        remaining = quantity
        for item in valid:
            if remaining == 0:
                break
            take = min(item.quantity, remaining)
            plan.append((item, take))
            remaining -= take

        result: list[tuple[str, date, int]] = []
        for item, take in plan:
            item.quantity -= take
            result.append((item.batch, item.expiry, take))

        self._last_supply[(patient, name)] = (today, days_supplied)
        return result

    def suggest_equivalent(self, medicine: str, today: date) -> list[str]:
        name = _clean_text(medicine, 'medicine')
        med = self._medicines.get(name)
        if med is None:
            return []
        names = [
            other.name
            for other in self._medicines.values()
            if other.name != name
            and other.active_ingredient == med.active_ingredient
            and self._remaining(other, today) > 0
        ]
        return sorted(names)

    def order_list(self, today: date) -> list[tuple[str, int]]:
        result: list[tuple[str, int]] = []
        for med in self._medicines.values():
            remaining = self._remaining(med, today)
            if remaining < med.low_stock_threshold:
                result.append((med.name, remaining))
        return sorted(result, key=lambda entry: entry[0])

    @staticmethod
    def _valid_batches(med: _Medicine, today: date) -> list[_Batch]:
        valid = [item for item in med.batches if item.quantity > 0 and item.expiry >= today]
        return sorted(valid, key=lambda item: item.expiry)

    def _remaining(self, med: _Medicine, today: date) -> int:
        return sum(item.quantity for item in self._valid_batches(med, today))
