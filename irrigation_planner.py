from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Iterable


@dataclass(frozen=True)
class Field:
    name: str
    soil_moisture: float
    crop_water_need: float
    rain_forecast: float
    area_dekar: float


def _to_number(value: Any, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be a number, got {value!r}") from exc
    if not math.isfinite(number):
        raise ValueError(f"{label} must be finite, got {value!r}")
    return number


def _validated_field(field: Field) -> tuple[str, float, float, float, float]:
    if not isinstance(field, Field):
        raise ValueError(f"expected Field instance, got {type(field).__name__}")
    soil = _to_number(field.soil_moisture, "soil_moisture")
    need = _to_number(field.crop_water_need, "crop_water_need")
    rain = _to_number(field.rain_forecast, "rain_forecast")
    area = _to_number(field.area_dekar, "area_dekar")
    if soil < 0 or need < 0 or rain < 0:
        raise ValueError(f"field {field.name!r} has a negative mm value")
    if area < 0:
        raise ValueError(f"field {field.name!r} has a negative area")
    return field.name, soil, need, rain, area


def _deficit_mm(soil: float, need: float, rain: float) -> float:
    return need - soil - rain


def _net_need_mm(soil: float, need: float, rain: float) -> float:
    return max(0.0, need - rain - soil)


def plan_irrigation(fields: Iterable[Field], daily_quota: float) -> dict[str, Any]:
    """Allocate a daily water quota (m3) across fields by mm deficit.

    Returns {'plan': {name: m3}, 'report': {'total_used', 'quota', 'unused'}}.
    """
    quota = _to_number(daily_quota, "daily_quota")
    if quota < 0:
        raise ValueError(f"daily_quota must be non-negative, got {daily_quota!r}")

    items = list(fields)
    validated = [_validated_field(f) for f in items]

    names = [entry[0] for entry in validated]
    if len(set(names)) != len(names):
        raise ValueError("field names must be unique")

    indexed = list(enumerate(validated))
    ordered = sorted(
        indexed,
        key=lambda pair: (-_deficit_mm(pair[1][1], pair[1][2], pair[1][3]), pair[0]),
    )

    allocations: dict[str, float] = {name: 0.0 for name in names}
    remaining = quota
    for _, (name, soil, need, rain, area) in ordered:
        if remaining <= 0:
            break
        volume = _net_need_mm(soil, need, rain) * area
        if volume <= 0:
            continue
        give = min(remaining, volume)
        allocations[name] = give
        remaining = remaining - give

    total_used = sum((allocations[name] for name in names), 0.0)
    if total_used > quota:
        total_used = quota
    unused = max(0.0, quota - total_used)

    plan = {name: allocations[name] for name in names}
    report = {"total_used": total_used, "quota": quota, "unused": unused}
    return {"plan": plan, "report": report}
