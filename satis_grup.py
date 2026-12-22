"""Satış kayıtlarını gruplar ve tarih/bölge ölçütüne göre süzer."""

from typing import Any

_GRUP_ALANLARI = ("urun", "bolge", "ay")


def grupla(kayitlar: list[dict[str, Any]], alan: str) -> list[tuple[str, int, int]]:
    """Kayitları alana göre gruplar; (anahtar, toplam_adet, ciro_kurus) listesi döndürür."""
    if alan not in _GRUP_ALANLARI:
        raise ValueError(f"alan 'urun', 'bolge' ya da 'ay' olmalı: '{alan}'")
    toplamlar: dict[str, list[Any]] = {}
    for kayit in kayitlar:
        if alan == "ay":
            etiket = kayit["tarih"][:7]
            anahtar = etiket
        elif alan == "bolge":
            etiket = kayit["bolge"]
            anahtar = etiket.casefold()
        else:
            etiket = kayit["urun"]
            anahtar = etiket
        grup = toplamlar.get(anahtar)
        if grup is None:
            grup = [etiket, 0, 0]
            toplamlar[anahtar] = grup
        grup[1] += kayit["adet"]
        grup[2] += kayit["adet"] * kayit["kurus"]
    sonuc = [(etiket, adet, ciro) for etiket, adet, ciro in toplamlar.values()]
    if alan == "ay":
        sonuc.sort(key=lambda satir: satir[0])
    else:
        sonuc.sort(key=lambda satir: (-satir[2], satir[0]))
    return sonuc


def suz(
    kayitlar: list[dict[str, Any]],
    bas: str | None = None,
    son: str | None = None,
    bolge: str | None = None,
) -> list[dict[str, Any]]:
    """Tarih aralığı (kapsayıcı) ve bölgeye göre kayıtları süzer; yeni liste döndürür."""
    if bas is not None and son is not None and bas > son:
        raise ValueError("başlangıç tarihi bitiş tarihinden sonra olamaz")
    bolge_anahtari = bolge.casefold() if bolge is not None else None
    sonuc: list[dict[str, Any]] = []
    for kayit in kayitlar:
        tarih = kayit["tarih"]
        if bas is not None and tarih < bas:
            continue
        if son is not None and tarih > son:
            continue
        if bolge_anahtari is not None and kayit["bolge"].casefold() != bolge_anahtari:
            continue
        sonuc.append(kayit)
    return sonuc
