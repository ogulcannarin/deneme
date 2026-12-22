import re
from typing import Any

_TUTAR_DESENI = re.compile(r'[0-9]+(?:[.,][0-9]{1,2})?')


def kurus(metin: str) -> int:
    if not isinstance(metin, str):
        raise ValueError('geçersiz tutar')
    temiz = metin.strip()
    if _TUTAR_DESENI.fullmatch(temiz) is None:
        raise ValueError('geçersiz tutar')
    ayrac = None
    for karakter in ('.', ','):
        if karakter in temiz:
            ayrac = karakter
            break
    if ayrac is None:
        tam_metin = temiz
        kesir_metni = ''
    else:
        tam_metin, kesir_metni = temiz.split(ayrac, 1)
    deger = int(tam_metin) * 100
    if kesir_metni:
        deger += int(kesir_metni.ljust(2, '0'))
    if deger <= 0:
        raise ValueError('geçersiz tutar')
    return deger


def paylari_bol(tutar_kurus: int, kisiler: list[str]) -> dict[str, int]:
    if not kisiler:
        raise ValueError('en az bir kişi gerekli')
    pay, artik = divmod(tutar_kurus, len(kisiler))
    sonuc: dict[str, int] = {}
    for sira, kisi in enumerate(kisiler):
        deger = pay + (1 if sira < artik else 0)
        sonuc[kisi] = sonuc.get(kisi, 0) + deger
    return sonuc


def bakiyeler(harcamalar: list[dict[str, Any]]) -> dict[str, int]:
    sonuc: dict[str, int] = {}
    for harcama in harcamalar:
        odeyen = harcama['odeyen']
        tutar = harcama['tutar']
        kisiler = harcama['kisiler']
        sonuc[odeyen] = sonuc.get(odeyen, 0) + tutar
        for kisi, pay in paylari_bol(tutar, kisiler).items():
            sonuc[kisi] = sonuc.get(kisi, 0) - pay
    return sonuc


def odemeler(bakiye: dict[str, int]) -> list[tuple[str, str, int]]:
    kalan: dict[str, int] = {ad: tutar for ad, tutar in bakiye.items() if tutar != 0}
    sonuc: list[tuple[str, str, int]] = []
    while kalan:
        borclular = [ad for ad, tutar in kalan.items() if tutar < 0]
        alacaklilar = [ad for ad, tutar in kalan.items() if tutar > 0]
        if not borclular or not alacaklilar:
            break
        borclu = min(borclular, key=lambda ad: (kalan[ad], ad))
        alacakli = min(alacaklilar, key=lambda ad: (-kalan[ad], ad))
        miktar = min(-kalan[borclu], kalan[alacakli])
        sonuc.append((borclu, alacakli, miktar))
        kalan[borclu] += miktar
        kalan[alacakli] -= miktar
        kalan = {ad: tutar for ad, tutar in kalan.items() if tutar != 0}
    return sonuc
