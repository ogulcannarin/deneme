'''Akıllı Otopark Yönetimi

Boş alan takibi, park yeri önerisi, rezervasyon, ücret hesaplama ve hatalı park tespiti
için kullanılan kütüphane modülü.
'''

from typing import Optional


def calculate_fee(minutes: int, hourly_rate: float) -> float:
    if minutes < 0:
        raise ValueError('minutes must not be negative')
    if hourly_rate < 0:
        raise ValueError('hourly_rate must not be negative')
    if minutes == 0 or hourly_rate == 0:
        return 0.0
    started_hours = (minutes + 59) // 60
    return float(started_hours * hourly_rate)


class ParkingLot:
    def __init__(self, space_ids: list[str]) -> None:
        if isinstance(space_ids, str):
            raise TypeError('space_ids must be a list of space ids, not a string')
        ids = list(space_ids)
        if not ids:
            raise ValueError('space_ids must not be empty')
        if len(set(ids)) != len(ids):
            raise ValueError('space_ids must not contain duplicates')
        self._order: list[str] = ids
        self._occupants: dict[str, Optional[str]] = {sid: None for sid in ids}
        self._reservations: dict[str, Optional[str]] = {sid: None for sid in ids}

    def _check_space(self, space_id: str) -> None:
        if space_id not in self._occupants:
            raise KeyError(space_id)

    @staticmethod
    def _check_plate(plate: str) -> None:
        if not isinstance(plate, str) or not plate.strip():
            raise ValueError('plate must be a non-empty string')

    def _is_free(self, space_id: str) -> bool:
        return self._occupants[space_id] is None and self._reservations[space_id] is None

    def free_spaces(self) -> list[str]:
        return [sid for sid in self._order if self._is_free(sid)]

    def recommend(self) -> str:
        for sid in self._order:
            if self._is_free(sid):
                return sid
        raise ValueError('no free space available')

    def occupy(self, space_id: str, plate: str) -> None:
        self._check_space(space_id)
        self._check_plate(plate)
        if self._occupants[space_id] is not None:
            raise ValueError('space is already occupied')
        self._occupants[space_id] = plate

    def release(self, space_id: str, minutes: int) -> None:
        self._check_space(space_id)
        if minutes < 0:
            raise ValueError('minutes must not be negative')
        if self._occupants[space_id] is None:
            raise ValueError('space is not occupied')
        self._occupants[space_id] = None
        self._reservations[space_id] = None

    def reserve(self, space_id: str, plate: str) -> None:
        self._check_space(space_id)
        self._check_plate(plate)
        if self._occupants[space_id] is not None:
            raise ValueError('cannot reserve an occupied space')
        if self._reservations[space_id] is not None:
            raise ValueError('space is already reserved')
        self._reservations[space_id] = plate

    def is_wrongly_parked(self, space_id: str, plate: str) -> bool:
        self._check_space(space_id)
        occupant = self._occupants[space_id]
        reserved_for = self._reservations[space_id]
        return (
            occupant is not None
            and reserved_for is not None
            and occupant == plate
            and reserved_for != plate
        )
