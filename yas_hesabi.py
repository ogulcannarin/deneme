"""Doğum tarihine göre yaş ve sonraki doğum gününe kalan süreyi hesaplar."""

from datetime import date, datetime
from typing import Optional, Tuple


def is_leap_year(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)


def days_in_month(year: int, month: int) -> int:
    if month == 2:
        return 29 if is_leap_year(year) else 28
    if month in (4, 6, 9, 11):
        return 30
    return 31


def birthday_anchor(dogum: date, year: int) -> date:
    """Verilen yıl için doğum günü çapası. 29 Şubat, artık olmayan yılda 1 Mart olur."""
    if dogum.month == 2 and dogum.day == 29 and not is_leap_year(year):
        return date(year, 3, 1)
    day = min(dogum.day, days_in_month(year, dogum.month))
    return date(year, dogum.month, day)


def add_months_clamped(dogum: date, n: int) -> date:
    """Doğum tarihine n ay ekler; gün, ayın son gününe kırpılır."""
    if n % 12 == 0:
        return birthday_anchor(dogum, dogum.year + n // 12)
    total = dogum.month - 1 + n
    year = dogum.year + total // 12
    month = total % 12 + 1
    day = min(dogum.day, days_in_month(year, month))
    return date(year, month, day)


def _normalize(value: object, name: str) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    raise TypeError(name + ' bir date nesnesi olmalıdır')


def _resolve(dogum: object, bugun: Optional[object]) -> Tuple[date, date]:
    birth = _normalize(dogum, 'dogum')
    if bugun is None:
        ref = date.today()
    else:
        ref = _normalize(bugun, 'bugun')
    if birth > ref:
        raise ValueError('Doğum tarihi referans tarihinden sonra olamaz')
    return birth, ref


def yas(dogum: date, bugun: Optional[date] = None) -> Tuple[int, int, int]:
    """Tam yıl, ay ve gün olarak yaşı döndürür."""
    birth, ref = _resolve(dogum, bugun)
    estimate = (ref.year - birth.year) * 12 + (ref.month - birth.month)
    n = max(0, estimate)
    while n > 0 and add_months_clamped(birth, n) > ref:
        n -= 1
    while add_months_clamped(birth, n + 1) <= ref:
        n += 1
    anchor = add_months_clamped(birth, n)
    return n // 12, n % 12, (ref - anchor).days


def sonraki_dogum_gunune_kalan(dogum: date, bugun: Optional[date] = None) -> int:
    """Bir sonraki doğum gününe kalan gün sayısını döndürür (doğum günüyse 0)."""
    birth, ref = _resolve(dogum, bugun)
    for year in (ref.year, ref.year + 1):
        candidate = birthday_anchor(birth, year)
        if candidate >= ref:
            return (candidate - ref).days
    raise ValueError('Sonraki doğum günü hesaplanamadı')
