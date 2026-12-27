from dataclasses import dataclass
from typing import Optional

ICU_TYPE = 'icu'
FREE = 'free'
OCCUPIED = 'occupied'
CLEANING = 'cleaning'


@dataclass
class _Bed:
    bed_id: str
    ward: str
    bed_type: str
    state: str = FREE
    patient_id: Optional[str] = None


@dataclass
class _Stay:
    ward: str
    bed_type: str
    severity: int
    bed_id: Optional[str] = None


@dataclass
class _Waiter:
    patient_id: str
    severity: int


class Hospital:
    def __init__(self, wards: list[tuple[str, dict[str, int]]]) -> None:
        self._beds: dict[str, _Bed] = {}
        self._waiting: dict[tuple[str, str], list[_Waiter]] = {}
        self._stays: dict[str, _Stay] = {}
        self._next_id = 1
        for ward, types in wards:
            if not isinstance(ward, str):
                raise TypeError('ward name must be a str')
            for bed_type, count in types.items():
                if not isinstance(bed_type, str):
                    raise TypeError('bed type must be a str')
                if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                    raise ValueError('bed count must be a non-negative int')
                key = (ward, bed_type)
                if key not in self._waiting:
                    self._waiting[key] = []
                for _ in range(count):
                    bed_id = 'bed-' + str(self._next_id)
                    self._next_id += 1
                    self._beds[bed_id] = _Bed(bed_id, ward, bed_type)

    def _check_key(self, ward: str, bed_type: str) -> None:
        if (ward, bed_type) not in self._waiting:
            raise ValueError('unknown ward/bed type pair: ' + repr((ward, bed_type)))

    def _find_free(self, ward: str, bed_type: str) -> Optional[_Bed]:
        for bed in self._beds.values():
            if bed.ward == ward and bed.bed_type == bed_type and bed.state == FREE:
                return bed
        return None

    @staticmethod
    def _occupy(bed: _Bed, patient_id: str) -> None:
        bed.state = OCCUPIED
        bed.patient_id = patient_id

    def _next_waiter_index(self, key: tuple[str, str]) -> int:
        queue = self._waiting[key]
        if key[1] == ICU_TYPE:
            return min(range(len(queue)), key=lambda i: queue[i].severity)
        return 0

    def admit(self, patient_id: str, ward: str, bed_type: str, severity: int) -> Optional[str]:
        self._check_key(ward, bed_type)
        if not isinstance(severity, int) or isinstance(severity, bool):
            raise TypeError('severity must be an int')
        if patient_id in self._stays:
            raise ValueError('patient already registered: ' + repr(patient_id))
        bed = self._find_free(ward, bed_type)
        if bed is None:
            self._stays[patient_id] = _Stay(ward, bed_type, severity, None)
            self._waiting[(ward, bed_type)].append(_Waiter(patient_id, severity))
            return None
        self._occupy(bed, patient_id)
        self._stays[patient_id] = _Stay(ward, bed_type, severity, bed.bed_id)
        return bed.bed_id

    def discharge(self, patient_id: str) -> str:
        stay = self._stays.get(patient_id)
        if stay is None or stay.bed_id is None:
            raise ValueError('patient is not in a bed: ' + repr(patient_id))
        bed = self._beds[stay.bed_id]
        bed.state = CLEANING
        bed.patient_id = None
        del self._stays[patient_id]
        return bed.bed_id

    def mark_cleaned(self, bed_id: str) -> None:
        bed = self._beds.get(bed_id)
        if bed is None:
            raise ValueError('unknown bed: ' + repr(bed_id))
        if bed.state != CLEANING:
            raise ValueError('bed is not waiting for cleaning: ' + repr(bed_id))
        bed.state = FREE
        key = (bed.ward, bed.bed_type)
        queue = self._waiting[key]
        if not queue:
            return None
        waiter = queue.pop(self._next_waiter_index(key))
        self._occupy(bed, waiter.patient_id)
        self._stays[waiter.patient_id].bed_id = bed.bed_id
        return None

    def transfer(self, patient_id: str, ward: str, bed_type: str) -> Optional[str]:
        self._check_key(ward, bed_type)
        stay = self._stays.get(patient_id)
        if stay is None or stay.bed_id is None:
            raise ValueError('patient is not in a bed: ' + repr(patient_id))
        target = self._find_free(ward, bed_type)
        if target is None:
            return None
        old_bed = self._beds[stay.bed_id]
        old_bed.state = CLEANING
        old_bed.patient_id = None
        self._occupy(target, patient_id)
        stay.ward = ward
        stay.bed_type = bed_type
        stay.bed_id = target.bed_id
        return target.bed_id

    def waiting_list(self, ward: str, bed_type: str) -> list[str]:
        queue = self._waiting.get((ward, bed_type), [])
        if bed_type == ICU_TYPE:
            ordered = sorted(queue, key=lambda w: w.severity)
        else:
            ordered = list(queue)
        return [w.patient_id for w in ordered]

    def occupancy_report(self) -> dict[tuple[str, str], dict[str, int]]:
        report: dict[tuple[str, str], dict[str, int]] = {}
        for key, queue in self._waiting.items():
            report[key] = {'total': 0, 'occupied': 0, 'cleaning': 0, 'free': 0, 'waiting': len(queue)}
        for bed in self._beds.values():
            counts = report[(bed.ward, bed.bed_type)]
            counts['total'] += 1
            counts[bed.state] += 1
        return report


def make_hospital() -> Hospital:
    return Hospital([('Yoğun Bakım', {'icu': 2}), ('Dahiliye', {'standard': 2})])
