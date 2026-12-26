"""In-memory hospital appointment scheduling library."""

from dataclasses import dataclass
from datetime import datetime
from typing import Optional

BOOKED = "booked"
CANCELLED = "cancelled"


@dataclass
class Doctor:
    """A doctor belonging to one branch with a daily working window."""

    doctor_id: str
    branch: str
    available_from: datetime
    available_to: datetime


@dataclass
class Appointment:
    """A booked appointment record."""

    id: int
    patient_id: str
    branch: str
    doctor_id: str
    start: datetime
    end: datetime
    urgency: int
    status: str = BOOKED

    def to_dict(self) -> dict[str, object]:
        """Return the appointment fields as a plain dictionary."""
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "branch": self.branch,
            "doctor_id": self.doctor_id,
            "start": self.start,
            "end": self.end,
            "urgency": self.urgency,
            "status": self.status,
        }

    def __getitem__(self, key: str) -> object:
        """Return the field named by key, as in to_dict()."""
        return self.to_dict()[key]


@dataclass
class WaitlistEntry:
    """A waiting patient for one specific doctor, branch and time slot."""

    seq: int
    patient_id: str
    branch: str
    doctor_id: str
    start: datetime
    end: datetime
    urgency: int


def _check_text(value: object, name: str) -> None:
    """Raise TypeError if value is not a str, or ValueError if it is blank.

    Args:
        value: The value to check.
        name: Argument name used in error messages.
    """
    if not isinstance(value, str):
        raise TypeError(f'{name} must be a str')
    if not value.strip():
        raise ValueError(f'{name} must not be empty')


def _check_time(value: object, name: str) -> None:
    """Raise TypeError if value is not a datetime.

    Args:
        value: The value to check.
        name: Argument name used in error messages.
    """
    if not isinstance(value, datetime):
        raise TypeError(f'{name} must be a datetime')


def _check_urgency(value: object) -> None:
    """Raise TypeError if value is not an int (bool is rejected).

    Args:
        value: The urgency value to check.
    """
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError('urgency must be an int')


def _overlaps(a_start: datetime, a_end: datetime, b_start: datetime, b_end: datetime) -> bool:
    """Half-open interval overlap: touching endpoints do not overlap."""
    return a_start < b_end and b_start < a_end


class Scheduler:
    """Books hospital appointments and manages waiting lists."""

    def __init__(self) -> None:
        """Create an empty scheduler with no doctors, appointments or waiting entries."""
        self._doctors: dict[str, Doctor] = {}
        self._appointments: dict[int, Appointment] = {}
        self._waitlist: list[WaitlistEntry] = []
        self._next_id: int = 1
        self._next_seq: int = 1

    def add_doctor(
        self,
        doctor_id: str,
        branch: str,
        available_from: datetime,
        available_to: datetime,
    ) -> None:
        """Register a doctor with a branch and a working window.

        Args:
            doctor_id: Unique doctor identifier.
            branch: Branch the doctor belongs to.
            available_from: Working start (inclusive).
            available_to: Working end (inclusive).

        Raises:
            TypeError: If an argument has the wrong type.
            ValueError: If a text value is blank, the window is empty or inverted,
                or the doctor already exists.
        """
        _check_text(doctor_id, 'doctor_id')
        _check_text(branch, 'branch')
        _check_time(available_from, 'available_from')
        _check_time(available_to, 'available_to')
        if available_from >= available_to:
            raise ValueError('available_from must be before available_to')
        if doctor_id in self._doctors:
            raise ValueError(f'doctor {doctor_id} already exists')
        self._doctors[doctor_id] = Doctor(doctor_id, branch, available_from, available_to)

    def _validate_request(
        self,
        patient_id: str,
        branch: str,
        doctor_id: str,
        start: datetime,
        end: datetime,
        urgency: int,
    ) -> Doctor:
        """Validate appointment arguments and return the matching doctor.

        Raises:
            TypeError: If an argument has the wrong type.
            ValueError: If the doctor is unknown, the branch does not match,
                or start is not before end.
        """
        _check_text(patient_id, 'patient_id')
        _check_text(branch, 'branch')
        _check_text(doctor_id, 'doctor_id')
        _check_time(start, 'start')
        _check_time(end, 'end')
        _check_urgency(urgency)
        doctor = self._doctors.get(doctor_id)
        if doctor is None:
            raise ValueError(f'unknown doctor {doctor_id}')
        if branch != doctor.branch:
            raise ValueError(f'doctor {doctor_id} does not belong to branch {branch}')
        if start >= end:
            raise ValueError('start must be before end')
        return doctor

    def book(
        self,
        patient_id: str,
        branch: str,
        doctor_id: str,
        start: datetime,
        end: datetime,
        urgency: int,
    ) -> Appointment:
        """Book an appointment within the doctor's working hours.

        Overlaps with the same doctor's booked appointments, or with the same
        patient's booked appointments, are rejected. Touching endpoints are allowed.

        Returns:
            The new booked Appointment.

        Raises:
            TypeError: If an argument has the wrong type.
            ValueError: If validation fails, the time is outside working hours,
                or an overlap exists.
        """
        doctor = self._validate_request(patient_id, branch, doctor_id, start, end, urgency)
        if start < doctor.available_from or end > doctor.available_to:
            raise ValueError('appointment is outside doctor working hours')
        for other in self._appointments.values():
            if other.status != BOOKED or not _overlaps(other.start, other.end, start, end):
                continue
            if other.doctor_id == doctor_id:
                raise ValueError('doctor already has an overlapping appointment')
            if other.patient_id == patient_id:
                raise ValueError('patient already has an overlapping appointment')
        appointment = Appointment(
            id=self._next_id,
            patient_id=patient_id,
            branch=branch,
            doctor_id=doctor_id,
            start=start,
            end=end,
            urgency=urgency,
            status=BOOKED,
        )
        self._next_id += 1
        self._appointments[appointment.id] = appointment
        return appointment

    def appointments_of(self, patient_id: str) -> list[Appointment]:
        """Return the booked (not cancelled) appointments of a patient."""
        return [
            appt
            for appt in self._appointments.values()
            if appt.patient_id == patient_id and appt.status == BOOKED
        ]

    def join_waitlist(
        self,
        patient_id: str,
        branch: str,
        doctor_id: str,
        start: datetime,
        end: datetime,
        urgency: int,
    ) -> WaitlistEntry:
        """Add a patient to the waiting list for an exact doctor, branch and slot.

        Returns:
            The created WaitlistEntry, carrying the arrival sequence number.

        Raises:
            TypeError: If an argument has the wrong type.
            ValueError: If validation fails.
        """
        self._validate_request(patient_id, branch, doctor_id, start, end, urgency)
        entry = WaitlistEntry(
            seq=self._next_seq,
            patient_id=patient_id,
            branch=branch,
            doctor_id=doctor_id,
            start=start,
            end=end,
            urgency=urgency,
        )
        self._next_seq += 1
        self._waitlist.append(entry)
        return entry

    def cancel(self, appointment_id: int) -> Optional[str]:
        """Cancel an appointment and place the best matching waiting patient into the freed slot.

        Waiting patients are ranked by highest urgency first (largest urgency
        number), ties broken by arrival order. A waiting patient is placed only
        if their doctor, branch, start and end exactly match the cancelled slot.

        Returns:
            The patient_id of the waiting patient who was placed, or None if no
            waiting patient could be placed.

        Raises:
            ValueError: If the appointment id is unknown.
        """
        appointment = self._appointments.pop(appointment_id, None)
        if appointment is None:
            raise ValueError(f'unknown appointment {appointment_id}')
        appointment.status = CANCELLED
        candidates = sorted(
            (
                entry
                for entry in self._waitlist
                if entry.doctor_id == appointment.doctor_id
                and entry.branch == appointment.branch
                and entry.start == appointment.start
                and entry.end == appointment.end
            ),
            key=lambda entry: (-entry.urgency, entry.seq),
        )
        for entry in candidates:
            try:
                placed = self.book(
                    entry.patient_id,
                    entry.branch,
                    entry.doctor_id,
                    entry.start,
                    entry.end,
                    entry.urgency,
                )
            except ValueError:
                continue
            self._waitlist = [other for other in self._waitlist if other.seq != entry.seq]
            return placed.patient_id
        return None
