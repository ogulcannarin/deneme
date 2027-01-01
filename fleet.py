'''In-memory fleet rental domain.

Vehicles are rented by exact class over inclusive date ranges. Late returns move or flag
later same-class bookings on the same vehicle, lifetime mileage sends a vehicle to
maintenance, and deposits and extra charges come from per-class rates.
'''
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

AVAILABLE = 'available'
RENTED = 'rented'
MAINTENANCE = 'maintenance'


@dataclass
class ClassRates:
    deposit: float
    late_fee_per_day: float
    km_fee: float


@dataclass
class Vehicle:
    vehicle_id: str
    vehicle_class: str
    mileage_limit: int
    total_km: int = 0
    status: str = AVAILABLE


@dataclass
class Rental:
    rental_id: int
    vehicle_id: str
    vehicle_class: str
    start: date
    end: date
    included_km: int
    deposit: float
    returned: bool = False


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_count(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _overlaps(a_start: date, a_end: date, b_start: date, b_end: date) -> bool:
    return a_start <= b_end and b_start <= a_end


class Fleet:
    def __init__(self) -> None:
        self._vehicles: dict[str, Vehicle] = {}
        self._rentals: dict[int, Rental] = {}
        self._rates: dict[str, ClassRates] = {
            'economy': ClassRates(200, 20, 0.5),
            'luxury': ClassRates(800, 20, 0.5),
        }
        self._next_rental_id: int = 1

    def set_rates(self, vehicle_class: str, deposit: float, late_fee_per_day: float, km_fee: float) -> None:
        if not isinstance(vehicle_class, str) or not vehicle_class:
            raise ValueError('vehicle_class must be a non-empty string')
        for name, value in (('deposit', deposit), ('late_fee_per_day', late_fee_per_day), ('km_fee', km_fee)):
            if not _is_number(value) or value < 0:
                raise ValueError(f'{name} must be a non-negative number')
        self._rates[vehicle_class] = ClassRates(deposit, late_fee_per_day, km_fee)

    def add_vehicle(self, vehicle_id: str, vehicle_class: str, mileage_limit: int) -> None:
        if not isinstance(vehicle_id, str) or not vehicle_id:
            raise ValueError('vehicle_id must be a non-empty string')
        if not isinstance(vehicle_class, str) or not vehicle_class:
            raise ValueError('vehicle_class must be a non-empty string')
        if not _is_count(mileage_limit) or mileage_limit <= 0:
            raise ValueError('mileage_limit must be a positive integer')
        if vehicle_id in self._vehicles:
            raise ValueError(f'vehicle {vehicle_id!r} already exists')
        self._vehicles[vehicle_id] = Vehicle(vehicle_id, vehicle_class, mileage_limit)

    def rent(self, vehicle_class: str, start: date, end: date, included_km: int = 0) -> int:
        if not isinstance(start, date) or not isinstance(end, date):
            raise ValueError('start and end must be date objects')
        if start > end:
            raise ValueError('start must not be after end')
        if not _is_count(included_km) or included_km < 0:
            raise ValueError('included_km must be a non-negative integer')
        rates = self._rates.get(vehicle_class)
        if rates is None:
            raise ValueError(f'no rates configured for class {vehicle_class!r}')
        vehicle = self._find_free_vehicle(vehicle_class, start, end)
        if vehicle is None:
            raise ValueError(f'no free vehicle of class {vehicle_class!r} for the requested dates')
        rental = Rental(
            rental_id=self._next_rental_id,
            vehicle_id=vehicle.vehicle_id,
            vehicle_class=vehicle_class,
            start=start,
            end=end,
            included_km=included_km,
            deposit=rates.deposit,
        )
        self._rentals[rental.rental_id] = rental
        self._next_rental_id += 1
        vehicle.status = RENTED
        return rental.rental_id

    def return_vehicle(self, rental_id: int, returned_on: date, mileage_driven: int) -> dict[str, object]:
        rental = self._get_rental(rental_id)
        if rental.returned:
            raise ValueError(f'rental {rental_id} is already returned')
        if not isinstance(returned_on, date):
            raise ValueError('returned_on must be a date object')
        if not _is_count(mileage_driven) or mileage_driven < 0:
            raise ValueError('mileage_driven must be a non-negative integer')
        if returned_on < rental.start:
            raise ValueError('returned_on must not be before the rental start')

        late_days = max(0, (returned_on - rental.end).days)
        rates = self._rates[rental.vehicle_class]
        km_over = max(0, mileage_driven - rental.included_km)
        extra = (
            Decimal(late_days) * Decimal(str(rates.late_fee_per_day))
            + Decimal(km_over) * Decimal(str(rates.km_fee))
        )

        rental.returned = True
        vehicle = self._vehicles[rental.vehicle_id]
        vehicle.total_km += mileage_driven
        if vehicle.total_km >= vehicle.mileage_limit:
            vehicle.status = MAINTENANCE
            maintenance = True
        else:
            vehicle.status = AVAILABLE
            maintenance = False

        moved: list[int] = []
        flagged: list[int] = []
        if late_days > 0:
            moved, flagged = self._handle_late_return(rental, returned_on)

        return {
            'late_days': late_days,
            'extra_charge': float(extra),
            'maintenance': maintenance,
            'moved': moved,
            'flagged': flagged,
        }

    def release_from_maintenance(self, vehicle_id: str) -> None:
        vehicle = self._get_vehicle(vehicle_id)
        if vehicle.status != MAINTENANCE:
            raise ValueError(f'vehicle {vehicle_id!r} is not in maintenance')
        vehicle.total_km = 0
        vehicle.status = AVAILABLE

    def vehicle_of(self, rental_id: int) -> str:
        return self._get_rental(rental_id).vehicle_id

    def vehicle_status(self, vehicle_id: str) -> str:
        return self._get_vehicle(vehicle_id).status

    def deposit(self, rental_id: int) -> float:
        return self._get_rental(rental_id).deposit

    def _get_vehicle(self, vehicle_id: str) -> Vehicle:
        vehicle = self._vehicles.get(vehicle_id)
        if vehicle is None:
            raise ValueError(f'unknown vehicle {vehicle_id!r}')
        return vehicle

    def _get_rental(self, rental_id: int) -> Rental:
        rental = self._rentals.get(rental_id)
        if rental is None:
            raise ValueError(f'unknown rental {rental_id!r}')
        return rental

    def _is_free(self, vehicle_id: str, start: date, end: date) -> bool:
        for rental in self._rentals.values():
            if rental.returned or rental.vehicle_id != vehicle_id:
                continue
            if _overlaps(rental.start, rental.end, start, end):
                return False
        return True

    def _find_free_vehicle(
        self,
        vehicle_class: str,
        start: date,
        end: date,
        exclude_vehicle_id: str = '',
    ) -> Vehicle | None:
        for vehicle in self._vehicles.values():
            if vehicle.vehicle_class != vehicle_class:
                continue
            if vehicle.status == MAINTENANCE:
                continue
            if vehicle.vehicle_id == exclude_vehicle_id:
                continue
            if self._is_free(vehicle.vehicle_id, start, end):
                return vehicle
        return None

    def _handle_late_return(self, rental: Rental, returned_on: date) -> tuple[list[int], list[int]]:
        blocked = sorted(
            (
                other for other in self._rentals.values()
                if not other.returned
                and other.vehicle_id == rental.vehicle_id
                and other.rental_id != rental.rental_id
                and other.start > rental.end
                and other.start <= returned_on
            ),
            key=lambda item: item.start,
        )
        moved: list[int] = []
        flagged: list[int] = []
        for booking in blocked:
            candidate = self._find_free_vehicle(
                booking.vehicle_class,
                booking.start,
                booking.end,
                exclude_vehicle_id=rental.vehicle_id,
            )
            if candidate is None:
                flagged.append(booking.rental_id)
                continue
            booking.vehicle_id = candidate.vehicle_id
            if candidate.status == AVAILABLE:
                candidate.status = RENTED
            moved.append(booking.rental_id)
        return moved, flagged
