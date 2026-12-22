from __future__ import annotations

import datetime
from typing import Iterable, Optional, Tuple

TURLER: Tuple[str, ...] = ('gun', 'hafta', 'ay')


def _pozitif_tam_sayi(deger: object, ad: str) -> int:
    if isinstance(deger, bool) or not isinstance(deger, int):
        raise ValueError(ad + ' tam sayi olmali')
    if deger < 1:
        raise ValueError(ad + ' 1 ya da daha buyuk olmali')
    return deger


class Kural:
    def __init__(
        self,
        tur: str,
        aralik: int = 1,
        gunler: Iterable[int] = (),
        bitis: Optional[datetime.date] = None,
        adet: Optional[int] = None,
    ) -> None:
        if not isinstance(tur, str) or tur not in TURLER:
            raise ValueError('tur gun, hafta ya da ay olmali')
        self.tur: str = tur
        self.aralik: int = _pozitif_tam_sayi(aralik, 'aralik')
        self.gunler: Tuple[int, ...] = _gunleri_hazirla(gunler, tur)
        if bitis is not None:
            if not isinstance(bitis, datetime.date) or isinstance(bitis, datetime.datetime):
                raise ValueError('bitis bir datetime.date ya da None olmali')
        self.bitis: Optional[datetime.date] = bitis
        if adet is not None:
            adet = _pozitif_tam_sayi(adet, 'adet')
        if bitis is not None and adet is not None:
            raise ValueError('bitis ve adet birlikte verilemez')
        self.adet: Optional[int] = adet


def _gunleri_hazirla(gunler: object, tur: str) -> Tuple[int, ...]:
    if isinstance(gunler, (str, bytes)):
        raise ValueError('gunler bir demet ya da liste olmali')
    try:
        secilen = list(gunler)  # type: ignore[call-overload]
    except TypeError:
        raise ValueError('gunler bir demet ya da liste olmali') from None
    for g in secilen:
        if isinstance(g, bool) or not isinstance(g, int) or not 0 <= g <= 6:
            raise ValueError('gunler 0 (pazartesi) ile 6 (pazar) arasinda tam sayilar olmali')
    if secilen and tur != 'hafta':
        raise ValueError('gunler yalnizca hafta turunde verilebilir')
    return tuple(sorted(set(secilen)))
