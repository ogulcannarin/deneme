"""Satış kayıtlarını CSV metninden okuyup doğrular."""

import csv
import re
from datetime import date
from typing import Any

_BASLIK_SUTUNLARI = ("tarih", "urun", "bolge", "adet", "fiyat")
_TARIH_RE = re.compile(r"([0-9]{4})-([0-9]{2})-([0-9]{2})")
_ADET_RE = re.compile(r"[0-9]+")
_FIYAT_RE = re.compile(r"([0-9]+)(?:\.([0-9]{1,2}))?")


def _satir_ayristir(satir: str, no: int) -> list[str]:
    try:
        alanlar = next(csv.reader([satir]))
    except csv.Error as hata:
        raise ValueError(f"satır {no}: CSV biçimi bozuk ({hata})") from None
    return [alan.strip() for alan in alanlar]


def _baslik_coz(alanlar: list[str]) -> dict[str, int]:
    if len(alanlar) != len(_BASLIK_SUTUNLARI):
        raise ValueError("başlık tam 5 sütun içermeli: tarih,urun,bolge,adet,fiyat")
    if sorted(alanlar) != sorted(_BASLIK_SUTUNLARI):
        raise ValueError(
            "başlık sütunları geçersiz; beklenen: tarih,urun,bolge,adet,fiyat"
        )
    return {ad: indeks for indeks, ad in enumerate(alanlar)}


def _tarih_coz(metin: str, no: int) -> str:
    eslesme = _TARIH_RE.fullmatch(metin)
    if eslesme is None:
        raise ValueError(f"satır {no}: tarih YYYY-AA-GG biçiminde olmalı: '{metin}'")
    try:
        date(int(eslesme.group(1)), int(eslesme.group(2)), int(eslesme.group(3)))
    except ValueError:
        raise ValueError(f"satır {no}: geçersiz tarih: '{metin}'") from None
    return metin


def _adet_coz(metin: str, no: int) -> int:
    if _ADET_RE.fullmatch(metin) is None or int(metin) <= 0:
        raise ValueError(f"satır {no}: adet pozitif tam sayı olmalı: '{metin}'")
    return int(metin)


def _fiyat_coz(metin: str, no: int) -> int:
    eslesme = _FIYAT_RE.fullmatch(metin)
    if eslesme is None:
        raise ValueError(
            f"satır {no}: fiyat negatif ya da biçimi bozuk (en fazla iki ondalık): '{metin}'"
        )
    lira = int(eslesme.group(1))
    kesir_metni = eslesme.group(2)
    kurus_kesir = int(kesir_metni.ljust(2, "0")) if kesir_metni else 0
    return lira * 100 + kurus_kesir


def _kayit_coz(alanlar: list[str], sutunlar: dict[str, int], no: int) -> dict[str, Any]:
    if len(alanlar) != len(_BASLIK_SUTUNLARI):
        raise ValueError(f"satır {no}: 5 alan bekleniyor, {len(alanlar)} bulundu")
    tarih = _tarih_coz(alanlar[sutunlar["tarih"]], no)
    urun = alanlar[sutunlar["urun"]]
    bolge = alanlar[sutunlar["bolge"]]
    if not urun:
        raise ValueError(f"satır {no}: ürün boş olamaz")
    if not bolge:
        raise ValueError(f"satır {no}: bölge boş olamaz")
    adet = _adet_coz(alanlar[sutunlar["adet"]], no)
    kurus = _fiyat_coz(alanlar[sutunlar["fiyat"]], no)
    return {"tarih": tarih, "urun": urun, "bolge": bolge, "adet": adet, "kurus": kurus}


def oku(metin: str) -> list[dict[str, Any]]:
    """CSV metnini doğrulanmış satış kayıtlarının listesine çevirir."""
    kayitlar: list[dict[str, Any]] = []
    sutunlar: dict[str, int] | None = None
    for no, ham in enumerate(metin.split("\n"), start=1):
        satir = ham.rstrip("\r")
        if not satir.strip():
            continue
        alanlar = _satir_ayristir(satir, no)
        if sutunlar is None:
            sutunlar = _baslik_coz(alanlar)
            continue
        kayitlar.append(_kayit_coz(alanlar, sutunlar, no))
    if sutunlar is None:
        raise ValueError("başlık satırı bulunamadı")
    return kayitlar
