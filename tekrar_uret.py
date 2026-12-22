from __future__ import annotations

import calendar
import datetime
from typing import Iterable, Iterator, Optional

from tekrar_kural import Kural


def _tarih_kontrol(deger: object, ad: str) -> None:
    if not isinstance(deger, datetime.date) or isinstance(deger, datetime.datetime):
        raise ValueError(ad + ' bir datetime.date olmali')


def _adaylar(baslangic: datetime.date, kural: Kural) -> Iterator[datetime.date]:
    if kural.tur == 'gun':
        adim = datetime.timedelta(days=kural.aralik)
        d = baslangic
        while True:
            yield d
            d = d + adim
    elif kural.tur == 'hafta':
        gunler = kural.gunler if kural.gunler else (baslangic.weekday(),)
        hafta_basi = baslangic - datetime.timedelta(days=baslangic.weekday())
        adim = datetime.timedelta(weeks=kural.aralik)
        while True:
            for g in gunler:
                d = hafta_basi + datetime.timedelta(days=g)
                if d >= baslangic:
                    yield d
            hafta_basi = hafta_basi + adim
    else:
        gun = baslangic.day
        ay_no = baslangic.year * 12 + baslangic.month - 1
        k = 0
        while True:
            yil, ay_indeks = divmod(ay_no + k * kural.aralik, 12)
            if yil > 9999:
                return
            ay = ay_indeks + 1
            son_gun = calendar.monthrange(yil, ay)[1]
            yield datetime.date(yil, ay, min(gun, son_gun))
            k += 1


def _uret(baslangic: datetime.date, kural: Kural, haric: frozenset) -> Iterator[datetime.date]:
    sayac = 0
    try:
        for d in _adaylar(baslangic, kural):
            if kural.bitis is not None and d > kural.bitis:
                return
            if kural.adet is not None and sayac >= kural.adet:
                return
            sayac += 1
            if d not in haric:
                yield d
    except OverflowError:
        return


def tarihler(
    baslangic: datetime.date,
    kural: Kural,
    atla: Iterable[datetime.date] = (),
) -> Iterator[datetime.date]:
    _tarih_kontrol(baslangic, 'baslangic')
    haric = frozenset(atla)
    return _uret(baslangic, kural, haric)


def sonraki(
    baslangic: datetime.date,
    kural: Kural,
    gun: datetime.date,
    atla: Iterable[datetime.date] = (),
) -> Optional[datetime.date]:
    _tarih_kontrol(baslangic, 'baslangic')
    _tarih_kontrol(gun, 'gun')
    for d in tarihler(baslangic, kural, atla):
        if d > gun:
            return d
    return None
