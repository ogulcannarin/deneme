"""In-memory tracking of medication dose times and remaining pill counts."""

from typing import Dict, List

_DIGITS = "0123456789"


def _validate_time(value: object) -> str:
    """Return value if it is a zero-padded 24-hour 'HH:MM' string, else raise ValueError."""
    if not isinstance(value, str) or len(value) != 5:
        raise ValueError(f"invalid time {value!r}: expected 'HH:MM'")
    if value[2] != ":":
        raise ValueError(f"invalid time {value!r}: expected 'HH:MM'")
    for index in (0, 1, 3, 4):
        if value[index] not in _DIGITS:
            raise ValueError(f"invalid time {value!r}: expected 'HH:MM'")
    hour = int(value[0:2])
    minute = int(value[3:5])
    if hour > 23 or minute > 59:
        raise ValueError(f"invalid time {value!r}: out of range")
    return value


class Medication:
    """A medicine with its daily dose times and the number of pills left."""

    def __init__(self, name: str, times: List[str], remaining: int) -> None:
        if not isinstance(name, str) or not name.strip():
            raise ValueError("name must be a non-empty string")
        if not isinstance(times, (list, tuple)):
            raise ValueError("times must be a list of 'HH:MM' strings")
        validated = [_validate_time(item) for item in times]
        if isinstance(remaining, bool) or not isinstance(remaining, int):
            raise TypeError("remaining must be an integer count")
        if remaining < 0:
            raise ValueError("remaining must not be negative")
        self.name: str = name
        self.times: List[str] = sorted(validated)
        self.remaining: int = remaining

    def take(self) -> None:
        """Consume one pill; raise ValueError and keep the count at 0 if none are left."""
        if self.remaining <= 0:
            raise ValueError(f"no pills left of {self.name!r}")
        self.remaining -= 1


class Cabinet:
    """In-memory store of medications keyed by medicine name."""

    def __init__(self) -> None:
        self._medications: Dict[str, Medication] = {}

    def add(self, medication: Medication) -> None:
        """Store the given Medication object itself under its name."""
        if not isinstance(medication, Medication):
            raise TypeError("only Medication objects can be added to a Cabinet")
        self._medications[medication.name] = medication

    def get(self, name: str) -> Medication:
        """Return the stored Medication object for name, or raise KeyError."""
        if name not in self._medications:
            raise KeyError(name)
        return self._medications[name]

    def names(self) -> List[str]:
        """Return the stored medicine names in sorted order."""
        return sorted(self._medications.keys())
