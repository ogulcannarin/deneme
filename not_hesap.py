import math
from collections.abc import Mapping
from typing import Any, Optional

from not_modeller import Degerlendirme, sayi_mi

HEDEF_AGIRLIK: float = 100.0
_TOLERANS: float = 1e-9


def puan_dogrula(puan: Any) -> None:
    if not sayi_mi(puan) or not 0 <= puan <= 100:
        raise ValueError('Puan 0 ile 100 arasında bir sayı olmalıdır.')


def degerlendirmeleri_normalize(degerlendirmeler: Any) -> list[Degerlendirme]:
    if isinstance(degerlendirmeler, Mapping):
        return [Degerlendirme(ad, agirlik) for ad, agirlik in degerlendirmeler.items()]
    liste = list(degerlendirmeler)
    for degerlendirme in liste:
        if not isinstance(degerlendirme, Degerlendirme):
            raise ValueError('Değerlendirme listesi yalnızca Degerlendirme nesneleri içermelidir.')
    return liste


def agirlik_toplami_tam_mi(degerlendirmeler: list[Degerlendirme]) -> bool:
    toplam = math.fsum(d.agirlik for d in degerlendirmeler)
    return abs(toplam - HEDEF_AGIRLIK) <= _TOLERANS


def ham_ortalama(notlar: Mapping[str, Any], degerlendirmeler: Any) -> float:
    liste = degerlendirmeleri_normalize(degerlendirmeler)
    if not agirlik_toplami_tam_mi(liste):
        raise ValueError('Değerlendirme ağırlıklarının toplamı 100 olmalıdır.')
    if not isinstance(notlar, Mapping):
        raise ValueError('Notlar bir sözlük olmalıdır.')
    for puan in notlar.values():
        if puan is not None:
            puan_dogrula(puan)
    katkilar = []
    for degerlendirme in liste:
        puan = notlar.get(degerlendirme.ad)
        if puan is None:
            puan = 0
        katkilar.append(puan * degerlendirme.agirlik)
    return math.fsum(katkilar) / HEDEF_AGIRLIK


def agirlikli_ortalama(notlar: Mapping[str, Any], degerlendirmeler: Any) -> float:
    return round(ham_ortalama(notlar, degerlendirmeler), 2)


def harf_notu(ortalama: float, final_notu: Optional[float] = None) -> str:
    if not sayi_mi(ortalama):
        raise ValueError('Ortalama bir sayı olmalıdır.')
    if final_notu is not None:
        if not sayi_mi(final_notu):
            raise ValueError('Final notu bir sayı olmalıdır.')
        if final_notu < 40:
            return 'FF'
    if ortalama >= 90:
        return 'AA'
    if ortalama >= 85:
        return 'BA'
    if ortalama >= 80:
        return 'BB'
    if ortalama >= 75:
        return 'CB'
    if ortalama >= 70:
        return 'CC'
    if ortalama >= 65:
        return 'DC'
    if ortalama >= 60:
        return 'DD'
    if ortalama >= 50:
        return 'FD'
    return 'FF'
