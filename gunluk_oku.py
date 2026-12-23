"""Günlük satırlarını ayrıştırır ve seviyelerini sayar."""

import datetime
import re
from typing import Optional

SEVIYELER = ("BİLGİ", "UYARI", "HATA")
_TARIH_RE = re.compile("[0-9]{4}-[0-9]{2}-[0-9]{2}")
_SAAT_RE = re.compile("[0-9]{2}:[0-9]{2}")


def _gecerli_tarih(metin: str) -> bool:
    if _TARIH_RE.fullmatch(metin) is None:
        return False
    yil, ay, gun = metin.split("-")
    try:
        datetime.date(int(yil), int(ay), int(gun))
    except ValueError:
        return False
    return True


def _gecerli_saat(metin: str) -> bool:
    if _SAAT_RE.fullmatch(metin) is None:
        return False
    saat, dakika = metin.split(":")
    return int(saat) <= 23 and int(dakika) <= 59


def _ayristir(satir: str) -> Optional[dict[str, str]]:
    parcalar = satir.split(" ", 3)
    if len(parcalar) != 4:
        return None
    tarih, saat, seviye, mesaj = parcalar
    if not _gecerli_tarih(tarih) or not _gecerli_saat(saat):
        return None
    if seviye not in SEVIYELER:
        return None
    if mesaj == "" or mesaj != mesaj.strip():
        return None
    return {"tarih": tarih, "saat": saat, "seviye": seviye, "mesaj": mesaj}


def oku(metin: str) -> tuple[list[dict[str, str]], list[int]]:
    """Metindeki kayıtları ve bozuk satır numaralarını dosya sırasıyla döndürür."""
    kayitlar: list[dict[str, str]] = []
    bozuk: list[int] = []
    for numara, satir in enumerate(metin.split("\n"), start=1):
        if satir.endswith("\r"):
            satir = satir[:-1]
        if satir == "":
            continue
        kayit = _ayristir(satir)
        if kayit is None:
            bozuk.append(numara)
        else:
            kayitlar.append(kayit)
    return kayitlar, bozuk


def say(kayitlar: list[dict[str, str]]) -> dict[str, int]:
    """Her seviyenin kayıt sayısını döndürür; geçmeyen seviyeler 0'dır."""
    sayim: dict[str, int] = {seviye: 0 for seviye in SEVIYELER}
    for kayit in kayitlar:
        seviye = kayit["seviye"]
        if seviye in sayim:
            sayim[seviye] += 1
    return sayim
