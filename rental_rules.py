'Tarih aralığı ve ücret kuralları; saf fonksiyonlar.'

from datetime import date
from typing import Dict


def overlaps(first_a: date, last_a: date, first_b: date, last_b: date) -> bool:
    'Kapalı iki tarih aralığı (uçlar dahil) en az bir gün ortaklaşıyorsa True döner.'
    return first_a <= last_b and first_b <= last_a


def validate_period(first_day: date, last_day: date) -> None:
    if last_day < first_day:
        raise ValueError('Bitiş günü başlangıç gününden önce olamaz.')


def late_days(last_day: date, return_day: date) -> int:
    'Son kiralama gününden sonra geçen gün sayısı; son günde ya da önce 0.'
    return max(0, (return_day - last_day).days)


def settle_return(
    daily_fee: float,
    deposit: float,
    last_day: date,
    return_day: date,
    damaged: bool,
    repair_fee: float,
) -> Dict[str, float]:
    late = late_days(last_day, return_day)
    late_fee = round(daily_fee * late, 2)
    charged_repair = round(repair_fee, 2) if damaged else 0.0
    refund = round(deposit - late_fee - charged_repair, 2)
    return {
        'late_fee': float(late_fee),
        'repair_fee': float(charged_repair),
        'deposit': float(deposit),
        'refund': float(refund),
    }
