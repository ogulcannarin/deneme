"""Persistent household medication tracker backed by a JSON file."""

import copy
import json
import os
import re
import tempfile
from typing import Any

_TIME_PATTERN = re.compile(r"([01][0-9]|2[0-3]):([0-5][0-9])")


class Tracker:
    """Tracks remaining stock and dose times per medication, saved to a JSON file."""

    def __init__(self, path: str) -> None:
        """Open the tracker bound to a JSON data file.

        Parameter path is the data file; a missing file starts an empty tracker.
        Raises ValueError if the existing file is unreadable or malformed.
        """
        self._path = os.fspath(path)
        self._medications: dict[str, dict[str, Any]] = self._load()

    def add_medication(self, name: str, count: int) -> None:
        """Add stock of a medication, creating it if needed, and save.

        Parameters are the medication name and a non-negative integer count.
        Raises ValueError for an invalid name or count, leaving state unchanged.
        """
        key = self._check_name(name)
        if isinstance(count, bool) or not isinstance(count, int):
            raise ValueError("count must be an integer")
        if count < 0:
            raise ValueError("count must not be negative")
        updated = copy.deepcopy(self._medications)
        entry = updated.get(key)
        if entry is None:
            updated[key] = {"remaining": count, "doses": []}
        else:
            entry["remaining"] += count
        self._save(updated)
        self._medications = updated

    def record_dose(self, name: str, time: str) -> None:
        """Record one dose at HH:MM, decrement the remaining count, and save.

        Raises ValueError for a malformed time or when no doses remain, leaving
        state unchanged. Raises KeyError for an unknown medication.
        """
        key = self._check_name(name)
        when = self._check_time(time)
        current = self._get(key)
        if current["remaining"] <= 0:
            raise ValueError(f"no remaining doses of {key}")
        updated = copy.deepcopy(self._medications)
        entry = updated[key]
        entry["remaining"] -= 1
        entry["doses"] = sorted(entry["doses"] + [when])
        self._save(updated)
        self._medications = updated

    def remaining(self, name: str) -> int:
        """Return the remaining dose count for a medication.

        Parameter name is the medication name. Raises KeyError if it is unknown.
        """
        return int(self._get(self._check_name(name))["remaining"])

    def dose_times(self, name: str) -> list[str]:
        """Return a sorted copy of the recorded dose times for a medication.

        Parameter name is the medication name. Raises KeyError if it is unknown.
        """
        return list(self._get(self._check_name(name))["doses"])

    @staticmethod
    def _check_name(name: Any) -> str:
        """Validate a medication name and return it stripped.

        Raises ValueError if the name is not a non-empty string.
        """
        if not isinstance(name, str) or not name.strip():
            raise ValueError("medication name must be a non-empty string")
        return name.strip()

    @staticmethod
    def _check_time(time: Any) -> str:
        """Validate a dose time in strict HH:MM form and return it.

        Raises ValueError if the value is not a valid HH:MM string.
        """
        if not isinstance(time, str) or _TIME_PATTERN.fullmatch(time) is None:
            raise ValueError(f"time must be HH:MM, got {time!r}")
        return time

    def _get(self, key: str) -> dict[str, Any]:
        """Return the stored entry for a medication key.

        Raises KeyError if the medication is unknown.
        """
        if key not in self._medications:
            raise KeyError(f"unknown medication: {key}")
        return self._medications[key]

    def _load(self) -> dict[str, dict[str, Any]]:
        """Read and validate the JSON data file, or return an empty mapping if absent.

        Raises ValueError if the file exists but cannot be read or parsed.
        """
        if not os.path.exists(self._path):
            return {}
        try:
            with open(self._path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"data file is unreadable: {self._path}") from exc
        return self._validate(data)

    def _validate(self, data: Any) -> dict[str, dict[str, Any]]:
        """Check the structure of loaded data and return a normalised copy.

        Parameter data is the parsed JSON value. Raises ValueError if it is invalid.
        """
        message = f"data file has invalid contents: {self._path}"
        if not isinstance(data, dict):
            raise ValueError(message)
        result: dict[str, dict[str, Any]] = {}
        for name, entry in data.items():
            if not isinstance(name, str) or not isinstance(entry, dict):
                raise ValueError(message)
            remaining = entry.get("remaining")
            doses = entry.get("doses")
            if isinstance(remaining, bool) or not isinstance(remaining, int) or remaining < 0:
                raise ValueError(message)
            if not isinstance(doses, list):
                raise ValueError(message)
            for dose in doses:
                if not isinstance(dose, str) or _TIME_PATTERN.fullmatch(dose) is None:
                    raise ValueError(message)
            result[name] = {"remaining": remaining, "doses": sorted(doses)}
        return result

    def _save(self, data: dict[str, dict[str, Any]]) -> None:
        """Write data to a temporary file and atomically replace the data file.

        Parameter data is the full mapping to persist.
        """
        directory = os.path.dirname(os.path.abspath(self._path))
        fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".medtracker-", suffix=".tmp")
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2, sort_keys=True)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, self._path)
