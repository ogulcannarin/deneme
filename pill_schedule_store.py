"""Ilac kayitlari icin veri modeli ve JSON ile kalici saklama."""

import json
import os
import re

FORMAT_VERSION = 1
_TIME_PATTERN = re.compile(r"([01][0-9]|2[0-3]):[0-5][0-9]")


def validate_time(value: object) -> str:
    """Return value if it is a valid HH:MM time string, otherwise raise ValueError."""
    if not isinstance(value, str) or _TIME_PATTERN.fullmatch(value) is None:
        raise ValueError(f"Gecersiz saat: {value!r}. HH:MM bicimi kullanin (ornek: 08:00).")
    return value


def validate_count(value: object) -> int:
    """Return value if it is a non-negative integer, otherwise raise ValueError."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("Adet tam sayi olmalidir.")
    if value < 0:
        raise ValueError("Adet negatif olamaz.")
    return value


def _clean_name(name: object) -> str:
    if not isinstance(name, str):
        raise ValueError("Ilac adi metin olmalidir.")
    cleaned = " ".join(name.split())
    if not cleaned:
        raise ValueError("Ilac adi bos olamaz.")
    return cleaned


class Tracker:
    """Ilaclari, saatlerini ve kalan adetlerini ekleme sirasiyla tutar."""

    def __init__(self) -> None:
        self._medicines: dict[str, tuple[list[str], int]] = {}

    def add(self, name: str, times: list[str], count: int) -> None:
        clean_name = _clean_name(name)
        if clean_name in self._medicines:
            raise ValueError(f"'{clean_name}' zaten kayitli. Adedi 'count' komutuyla guncelleyin.")
        if not isinstance(times, (list, tuple)) or not times:
            raise ValueError("En az bir saat gerekli.")
        clean_times = sorted({validate_time(item) for item in times})
        self._medicines[clean_name] = (clean_times, validate_count(count))

    def set_count(self, name: str, count: int) -> None:
        clean_name = _clean_name(name)
        if clean_name not in self._medicines:
            raise KeyError(f"'{clean_name}' kayitli degil.")
        times = self._medicines[clean_name][0]
        self._medicines[clean_name] = (times, validate_count(count))

    def summary(self) -> list[str]:
        lines: list[str] = []
        for name, (times, count) in self._medicines.items():
            time_text = ", ".join(times)
            lines.append(f"{name} | saatler: {time_text} | kalan adet: {count}")
        return lines

    def records(self) -> list[dict[str, object]]:
        return [
            {"name": name, "times": list(times), "count": count}
            for name, (times, count) in self._medicines.items()
        ]


def save_tracker(tracker: Tracker, path: str) -> None:
    """Write tracker data as JSON to path atomically (temp file, then replace)."""
    target = os.fspath(path)
    temp_path = target + ".tmp"
    payload = {"version": FORMAT_VERSION, "medicines": tracker.records()}
    with open(temp_path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
    os.replace(temp_path, target)


def load_tracker(path: str) -> Tracker:
    """Load a Tracker from a JSON file written by save_tracker."""
    source = os.fspath(path)
    try:
        with open(source, "r", encoding="utf-8") as handle:
            data = json.load(handle)
    except ValueError as exc:
        raise ValueError(f"Veri dosyasi bozuk ya da okunamiyor: {source}") from exc
    medicines = data.get("medicines") if isinstance(data, dict) else None
    if not isinstance(medicines, list):
        raise ValueError(f"Veri dosyasi beklenen bicimde degil: {source}")
    tracker = Tracker()
    for record in medicines:
        if not isinstance(record, dict):
            raise ValueError(f"Veri dosyasi bozuk (kayit hatali): {source}")
        try:
            tracker.add(record.get("name"), record.get("times"), record.get("count"))
        except ValueError as exc:
            raise ValueError(f"Veri dosyasi bozuk ({exc}): {source}") from exc
    return tracker
