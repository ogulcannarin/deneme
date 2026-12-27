# Irrigation Planner

A small pure-Python module that builds a daily irrigation plan for fields.

## Model

- `Field(name, soil_moisture, crop_water_need, rain_forecast, area_dekar)`
- Soil moisture, crop water need and rain forecast are in millimetres (mm).
- Area is in dekar. 1 mm on 1 dekar equals 1 m3.

## Calculation

- Net need (mm): `max(0, crop_water_need - rain_forecast - soil_moisture)`
- Volume (m3): net need (mm) multiplied by area (dekar)
- Priority: fields are ranked by the mm deficit `crop_water_need - soil_moisture - rain_forecast`, largest first. Area is ignored for ranking. Ties keep input order.

## Usage

```python
from irrigation_planner import Field, plan_irrigation

fields = [
    Field(name="A", soil_moisture=4, crop_water_need=20, rain_forecast=0, area_dekar=1),
    Field(name="B", soil_moisture=0, crop_water_need=10, rain_forecast=0, area_dekar=1),
]
result = plan_irrigation(fields, 25)
result["plan"]    # {'A': 16.0, 'B': 9.0}
result["report"]  # {'total_used': 25.0, 'quota': 25.0, 'unused': 0.0}
```

## Quota rules

- The quota is in cubic metres per day. A negative quota (including values just below zero) raises `ValueError`. A zero quota is valid and yields 0 m3 for every field.
- When the quota is short, it is spent in priority order. The last field that receives water may get a partial allocation.
- Each call is independent and stateless. A second run on the same day builds a new plan with the full quota.

## Errors

Invalid inputs raise `ValueError`: a negative or non-finite quota, negative or non-finite field values, a negative area, or duplicate field names.
