"""Harcama kayıtlarını UTF-8 bir dosyada saklar ve aylık toplamını hesaplar."""
import datetime
import json
import os
import re
from decimal import Decimal

_TUTAR_DESENI = re.compile(r"(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+)(?:,[0-9]+)?")
_TARIH_DESENI = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")


def _tutari_dogrula(tutar: str) -> None:
    if not isinstance(tutar, str) or _TUTAR_DESENI.fullmatch(tutar) is None:
        raise ValueError(
            f"Tutar 12,50, 120 veya 1.250,00 biçiminde olmalı: {tutar!r}"
        )


def _tarihi_dogrula(tarih: str) -> datetime.date:
    if not isinstance(tarih, str) or _TARIH_DESENI.fullmatch(tarih) is None:
        raise ValueError(f"Tarih YYYY-AA-GG biçiminde olmalı: {tarih!r}")
    try:
        return datetime.date.fromisoformat(tarih)
    except ValueError as hata:
        raise ValueError(f"Geçersiz tarih: {tarih!r}") from hata


def _tutari_coz(tutar: str) -> Decimal:
    """Türkçe biçimdeki tutar metnini (1.250,00) Decimal'e çevirir."""
    normal = tutar.replace(".", "").replace(",", ".")
    return Decimal(normal)


class ExpenseStore:
    def __init__(self, path: str) -> None:
        self._path = path
        self._kayitlar: list[tuple[str, str, str]] = []
        self._yukle()

    def _yukle(self) -> None:
        if not os.path.exists(self._path):
            return
        with open(self._path, "r", encoding="utf-8") as dosya:
            metin = dosya.read()
        for satir in metin.split("\n"):
            if not satir.strip():
                continue
            try:
                veri = json.loads(satir)
                tarih = veri["tarih"]
                tutar = veri["tutar"]
                aciklama = veri["aciklama"]
            except (ValueError, KeyError, TypeError) as hata:
                raise ValueError(f"Kayıt dosyası bozuk: {self._path}") from hata
            _tarihi_dogrula(tarih)
            _tutari_dogrula(tutar)
            if not isinstance(aciklama, str):
                raise ValueError(f"Kayıt dosyası bozuk: {self._path}")
            self._kayitlar.append((tarih, tutar, aciklama))

    def add(self, amount: str, description: str, date: str) -> None:
        """Harcamayı doğrular, dosyaya ekler ve bellekteki listeye alır."""
        _tutari_dogrula(amount)
        _tarihi_dogrula(date)
        if not isinstance(description, str):
            raise ValueError("Açıklama metin olmalı.")
        satir = json.dumps(
            {"tarih": date, "tutar": amount, "aciklama": description},
            ensure_ascii=False,
        )
        with open(self._path, "a", encoding="utf-8") as dosya:
            dosya.write(satir + "\n")
        self._kayitlar.append((date, amount, description))

    def entries(self) -> list[tuple[str, str, str]]:
        """Harcamaları eklenme sırasıyla (tarih, tutar metni, açıklama) olarak döner."""
        return list(self._kayitlar)

    def month_total(self, year: int, month: int) -> Decimal:
        """Verilen takvim ayına düşen harcamaların Decimal toplamını döner."""
        toplam = Decimal("0")
        for tarih, tutar, _ in self._kayitlar:
            gun = datetime.date.fromisoformat(tarih)
            if gun.year == year and gun.month == month:
                toplam += _tutari_coz(tutar)
        return toplam

    def largest(self, year: int, month: int, count: int) -> list[tuple[str, str, str]]:
        """Verilen ayın en büyük `count` harcamasını tutara göre azalan sırada döner.

        Tutarlar sayısal olarak karşılaştırılır; döndürülen tutar metni aynen korunur.
        Ayda `count` kadar harcama yoksa o aydaki tüm harcamalar döner.
        """
        adaylar: list[tuple[str, str, str]] = []
        for kayit in self._kayitlar:
            gun = datetime.date.fromisoformat(kayit[0])
            if gun.year == year and gun.month == month:
                adaylar.append(kayit)
        adaylar.sort(key=lambda kayit: _tutari_coz(kayit[1]), reverse=True)
        if count <= 0:
            return []
        return adaylar[:count]
