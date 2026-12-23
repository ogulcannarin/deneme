from datetime import date, timedelta
from typing import Optional, Sequence

from nobet_kisi import Kisi


def planla(
    kisiler: Sequence[Kisi], baslangic: date, gun_sayisi: int
) -> list[tuple[date, Optional[str]]]:
    liste = list(kisiler)
    if not liste:
        raise ValueError('kisiler boş olamaz')
    adlar = [k.ad for k in liste]
    if len(set(adlar)) != len(adlar):
        raise ValueError('kisiler içinde aynı ad birden fazla kez geçemez')
    if gun_sayisi < 1:
        raise ValueError('gun_sayisi en az 1 olmalıdır')

    nobet_sayisi: dict[str, int] = {ad: 0 for ad in adlar}
    onceki_nobetci: Optional[str] = None
    plan: list[tuple[date, Optional[str]]] = []

    for i in range(gun_sayisi):
        gun = baslangic + timedelta(days=i)
        secilen: Optional[str] = None
        secilen_sayi = 0
        for kisi in liste:
            izinli = not kisi.musait(gun)
            if izinli and kisi.ad == onceki_nobetci:
                continue
            sayi = nobet_sayisi[kisi.ad]
            if secilen is None or sayi < secilen_sayi:
                secilen = kisi.ad
                secilen_sayi = sayi
        if secilen is not None:
            nobet_sayisi[secilen] += 1
        plan.append((gun, secilen))
        onceki_nobetci = secilen

    return plan
