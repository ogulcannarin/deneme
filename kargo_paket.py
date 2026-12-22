import math
from typing import Any


def _olcu(deger: Any, ad: str) -> float:
    """Bir ölçü değerini doğrular ve float olarak döndürür.

    Sayısal değilse, nan ise ya da 0 veya negatifse ValueError fırlatır.
    inf kabul edilir.
    """
    try:
        sayi = float(deger)
    except (TypeError, ValueError):
        raise ValueError(ad + ' sayısal olmalı') from None
    if math.isnan(sayi) or sayi <= 0:
        raise ValueError(ad + ' 0dan büyük olmalı')
    return sayi


class Paket:
    """Kargo paketinin boyutlarını ve ağırlığını (cm, kg) tutar."""

    def __init__(self, en: Any, boy: Any, yukseklik: Any, agirlik: Any) -> None:
        """Paketi oluşturur; tüm değerler 0'dan büyük sayı olmalıdır.

        Geçersiz bir değerde ValueError fırlatır.
        """
        self._en = _olcu(en, 'en')
        self._boy = _olcu(boy, 'boy')
        self._yukseklik = _olcu(yukseklik, 'yukseklik')
        self._agirlik = _olcu(agirlik, 'agirlik')

    @property
    def en(self) -> float:
        """Paketin eni (cm)."""
        return self._en

    @property
    def boy(self) -> float:
        """Paketin boyu (cm)."""
        return self._boy

    @property
    def yukseklik(self) -> float:
        """Paketin yüksekliği (cm)."""
        return self._yukseklik

    @property
    def agirlik(self) -> float:
        """Paketin gerçek ağırlığı (kg)."""
        return self._agirlik

    @property
    def desi(self) -> float:
        """Desi değeri: en x boy x yükseklik / 3000, 2 ondalığa yuvarlanmış."""
        hacim = self._en * self._boy * self._yukseklik
        return round(hacim / 3000, 2)

    @property
    def ucretli_agirlik(self) -> float:
        """Ücretli ağırlık: desi ile gerçek ağırlıktan büyük olanı (kg)."""
        return max(self.desi, self._agirlik)
