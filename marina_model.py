import json
import math
import os
from datetime import date, timedelta
from typing import Any, Optional


def _finite_number(value: Any, label: str) -> float:
    if isinstance(value, bool):
        raise ValueError(f'{label} sayı olmalı: {value}')
    try:
        number = float(value)
    except (TypeError, ValueError):
        raise ValueError(f'{label} sayı olmalı: {value}') from None
    if not math.isfinite(number):
        raise ValueError(f'{label} sonlu bir sayı olmalı: {value}')
    return number


def _positive(value: Any, label: str) -> float:
    number = _finite_number(value, label)
    if number <= 0:
        raise ValueError(f'{label} sıfırdan büyük olmalı: {value}')
    return number


def _non_negative(value: Any, label: str) -> float:
    number = _finite_number(value, label)
    if number < 0:
        raise ValueError(f'{label} negatif olamaz: {value}')
    return number


def _required_text(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{label} boş olamaz')
    return value.strip()


def _optional_text(value: Any, label: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f'{label} metin olmalı')
    return value.strip()


def _span(arrival: date, departure: Optional[date]) -> tuple[date, Optional[date]]:
    if departure is None:
        return arrival, None
    if departure > arrival:
        return arrival, departure
    return arrival, arrival + timedelta(days=1)


def _overlaps(first_arrival: date, first_departure: Optional[date], second_arrival: date, second_departure: Optional[date]) -> bool:
    first_start, first_end = _span(first_arrival, first_departure)
    second_start, second_end = _span(second_arrival, second_departure)
    if first_end is not None and second_start >= first_end:
        return False
    if second_end is not None and first_start >= second_end:
        return False
    return True


class Berth:
    def __init__(self, number: str, max_length: float) -> None:
        self.number = _required_text(number, 'Yer numarası')
        self.max_length = _positive(max_length, 'Yerin en fazla boyu')


class Boat:
    def __init__(self, name: str, length: float, owner: str, contact: str) -> None:
        self.name = _required_text(name, 'Tekne adı')
        self.length = _positive(length, 'Tekne boyu')
        self.owner = _required_text(owner, 'Sahip adı')
        self.contact = _optional_text(contact, 'İletişim')


class Stay:
    def __init__(
        self,
        boat_name: str,
        berth_number: str,
        arrival: date,
        departure: Optional[date] = None,
        electricity_kwh: float = 0.0,
        water_m3: float = 0.0,
        paid: bool = False,
    ) -> None:
        self.boat_name = _required_text(boat_name, 'Tekne adı')
        self.berth_number = _required_text(berth_number, 'Yer numarası')
        if not isinstance(arrival, date):
            raise ValueError('Giriş tarihi geçersiz')
        if departure is not None:
            if not isinstance(departure, date):
                raise ValueError('Çıkış tarihi geçersiz')
            if departure < arrival:
                raise ValueError('Çıkış tarihi giriş tarihinden önce olamaz')
        self.arrival = arrival
        self.departure = departure
        self.electricity_kwh = _non_negative(electricity_kwh, 'Elektrik')
        self.water_m3 = _non_negative(water_m3, 'Su')
        self.paid = bool(paid)


class Marina:
    def __init__(self) -> None:
        self.berths: dict[str, Berth] = {}
        self.boats: dict[str, Boat] = {}
        self.stays: list[Stay] = []
        self.meter_fee = 0.0
        self.kwh_price = 0.0
        self.m3_price = 0.0

    def add_berth(self, berth: Berth) -> None:
        if berth.number in self.berths:
            raise ValueError(f'Bu yer zaten kayıtlı: {berth.number}')
        self.berths[berth.number] = berth

    def add_boat(self, boat: Boat) -> None:
        if boat.name in self.boats:
            raise ValueError(f'Bu tekne zaten kayıtlı: {boat.name}')
        self.boats[boat.name] = boat

    def get_boat(self, name: str) -> Boat:
        if name not in self.boats:
            raise KeyError(f'Tekne bulunamadı: {name}')
        return self.boats[name]

    def get_berth(self, number: str) -> Berth:
        if number not in self.berths:
            raise KeyError(f'Yer bulunamadı: {number}')
        return self.berths[number]

    def get_stay(self, index: int) -> Stay:
        if isinstance(index, bool) or not isinstance(index, int):
            raise KeyError('Konaklama numarası bulunamadı')
        if index < 0 or index >= len(self.stays):
            raise KeyError('Konaklama numarası bulunamadı')
        return self.stays[index]

    def set_rates(self, meter_fee: float, kwh_price: float, m3_price: float) -> None:
        meter = _non_negative(meter_fee, 'Metre ücreti')
        kwh = _non_negative(kwh_price, 'Elektrik birim ücreti')
        m3 = _non_negative(m3_price, 'Su birim ücreti')
        self.meter_fee = meter
        self.kwh_price = kwh
        self.m3_price = m3

    def _conflicts(self, berth_number: str, arrival: date, departure: Optional[date], exclude: Optional[Stay] = None) -> bool:
        for stay in self.stays:
            if stay is exclude or stay.berth_number != berth_number:
                continue
            if _overlaps(stay.arrival, stay.departure, arrival, departure):
                return True
        return False

    def check_in(self, boat_name: str, berth_number: str, arrival: date, departure: Optional[date] = None) -> Stay:
        boat = self.get_boat(boat_name)
        berth = self.get_berth(berth_number)
        stay = Stay(boat.name, berth.number, arrival, departure)
        if boat.length > berth.max_length:
            raise ValueError(f'Tekne boyu ({boat.length:.2f} m) yerin en fazla boyunu ({berth.max_length:.2f} m) aşıyor')
        if self._conflicts(berth.number, arrival, departure):
            raise ValueError(f'Yer {berth.number} bu tarihlerde dolu')
        self.stays.append(stay)
        return stay

    def record_usage(self, stay_index: int, electricity_kwh: float, water_m3: float) -> None:
        stay = self.get_stay(stay_index)
        electricity = _non_negative(electricity_kwh, 'Elektrik')
        water = _non_negative(water_m3, 'Su')
        stay.electricity_kwh = electricity
        stay.water_m3 = water

    def mark_paid(self, stay_index: int) -> None:
        self.get_stay(stay_index).paid = True

    def checkout(self, stay_index: int, departure: date) -> None:
        stay = self.get_stay(stay_index)
        if not isinstance(departure, date):
            raise ValueError('Çıkış tarihi geçersiz')
        if departure < stay.arrival:
            raise ValueError('Çıkış tarihi giriş tarihinden önce olamaz')
        if self._conflicts(stay.berth_number, stay.arrival, departure, exclude=stay):
            raise ValueError(f'Yer {stay.berth_number} bu tarihlerde dolu')
        stay.departure = departure

    def unpaid(self) -> list[Stay]:
        return [stay for stay in self.stays if not stay.paid]

    def suggest_berth(self, boat_name: str, arrival: date, departure: Optional[date] = None) -> Optional[Berth]:
        boat = self.get_boat(boat_name)
        if departure is not None and departure < arrival:
            raise ValueError('Çıkış tarihi giriş tarihinden önce olamaz')
        for number in sorted(self.berths):
            berth = self.berths[number]
            if berth.max_length < boat.length:
                continue
            if not self._conflicts(number, arrival, departure):
                return berth
        return None

    def _to_dict(self) -> dict:
        return {
            'version': 1,
            'rates': {
                'meter_fee': self.meter_fee,
                'kwh_price': self.kwh_price,
                'm3_price': self.m3_price,
            },
            'berths': [
                {'number': berth.number, 'max_length': berth.max_length}
                for berth in self.berths.values()
            ],
            'boats': [
                {'name': boat.name, 'length': boat.length, 'owner': boat.owner, 'contact': boat.contact}
                for boat in self.boats.values()
            ],
            'stays': [
                {
                    'boat_name': stay.boat_name,
                    'berth_number': stay.berth_number,
                    'arrival': stay.arrival.isoformat(),
                    'departure': None if stay.departure is None else stay.departure.isoformat(),
                    'electricity_kwh': stay.electricity_kwh,
                    'water_m3': stay.water_m3,
                    'paid': stay.paid,
                }
                for stay in self.stays
            ],
        }

    def save(self, path: str) -> None:
        text = json.dumps(self._to_dict(), ensure_ascii=False, indent=2)
        temporary = path + '.tmp'
        with open(temporary, 'w', encoding='utf-8') as handle:
            handle.write(text)
        os.replace(temporary, path)

    @classmethod
    def load(cls, path: str) -> 'Marina':
        try:
            with open(path, encoding='utf-8') as handle:
                text = handle.read()
        except FileNotFoundError:
            return cls()
        try:
            data = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ValueError(f'Veri dosyası bozuk (JSON okunamadı): {exc.msg}') from None
        return cls._from_dict(data)

    @classmethod
    def _from_dict(cls, data: Any) -> 'Marina':
        if not isinstance(data, dict):
            raise ValueError('Veri dosyası bozuk: kök nesne sözlük olmalı')
        marina = cls()
        try:
            rates = data.get('rates', {})
            marina.set_rates(
                rates.get('meter_fee', 0.0),
                rates.get('kwh_price', 0.0),
                rates.get('m3_price', 0.0),
            )
            for item in data.get('berths', []):
                marina.add_berth(Berth(item['number'], item['max_length']))
            for item in data.get('boats', []):
                marina.add_boat(Boat(item['name'], item['length'], item['owner'], item['contact']))
            for item in data.get('stays', []):
                departure_text = item.get('departure')
                departure = None if departure_text is None else date.fromisoformat(departure_text)
                stay = Stay(
                    item['boat_name'],
                    item['berth_number'],
                    date.fromisoformat(item['arrival']),
                    departure,
                    item.get('electricity_kwh', 0.0),
                    item.get('water_m3', 0.0),
                    item.get('paid', False),
                )
                marina.get_boat(stay.boat_name)
                marina.get_berth(stay.berth_number)
                if marina._conflicts(stay.berth_number, stay.arrival, stay.departure):
                    raise ValueError('Veri tutarsız: aynı yer aynı tarihlerde birden fazla kez kayıtlı')
                marina.stays.append(stay)
        except (KeyError, TypeError, AttributeError, IndexError) as exc:
            detail = str(exc.args[0]) if exc.args else 'bilinmeyen alan'
            raise ValueError(f'Veri dosyası bozuk: {detail}') from None
        return marina
