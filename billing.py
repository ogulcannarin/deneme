import math

from marina_model import Boat, Stay


def _price(value: object, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f'{label} sayı olmalı: {value}')
    try:
        number = float(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        raise ValueError(f'{label} sayı olmalı: {value}') from None
    if not math.isfinite(number) or number < 0:
        raise ValueError(f'{label} negatif olamaz veya sonlu değil: {value}')
    return number


def bill(stay: Stay, boat: Boat, meter_fee: float, kwh_price: float, m3_price: float) -> dict:
    meter = _price(meter_fee, 'Metre ücreti')
    kwh = _price(kwh_price, 'Elektrik birim ücreti')
    m3 = _price(m3_price, 'Su birim ücreti')
    if stay.departure is None:
        raise ValueError('Çıkış tarihi girilmeden hesap çıkarılamaz')
    days = max(1, (stay.departure - stay.arrival).days)
    per_meter = days * boat.length * meter
    electricity = stay.electricity_kwh * kwh
    water = stay.water_m3 * m3
    total = per_meter + electricity + water
    return {
        'days': days,
        'per_meter': per_meter,
        'electricity': electricity,
        'water': water,
        'total': total,
    }
