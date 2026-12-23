from typing import Any

GECERLI_KDV: frozenset[int] = frozenset({0, 1, 10, 20})


def _tam_sayi_mi(deger: Any) -> bool:
    return isinstance(deger, int) and not isinstance(deger, bool)


class Kalem:
    """Faturadaki tek bir kalem. Tutarlar kuruş cinsinden tam sayıdır."""

    def __init__(self, ad: str, adet: int, birim: int, kdv: int) -> None:
        if not isinstance(ad, str):
            raise ValueError('ad metin olmalı')
        temiz_ad = ad.strip()
        if not temiz_ad:
            raise ValueError('ad boş olamaz')
        if not _tam_sayi_mi(adet) or adet <= 0:
            raise ValueError('adet pozitif tam sayı olmalı')
        if not _tam_sayi_mi(birim) or birim < 0:
            raise ValueError('birim 0 ya da büyük tam sayı olmalı')
        if not _tam_sayi_mi(kdv) or kdv not in GECERLI_KDV:
            raise ValueError('kdv 0, 1, 10 ya da 20 olmalı')
        self.ad: str = temiz_ad
        self.adet: int = adet
        self.birim: int = birim
        self.kdv: int = kdv

    @property
    def tutar(self) -> int:
        return self.adet * self.birim
