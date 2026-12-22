import math
from decimal import Decimal
from typing import Dict

from kargo_paket import Paket

_TABAN: Dict[int, int] = {1: 5000, 2: 6500, 3: 8000}
_EK_KG: Dict[int, int] = {1: 900, 2: 1200, 3: 1500}
_AGIRLIK_SINIRI = 30.0


def ucret(paket: Paket, bolge: int, ekspres: bool = False) -> int:
    """Kargo ücretini kuruş (tam sayı) olarak hesaplar.

    paket: ücretli ağırlığı hesaplanacak Paket.
    bolge: 1, 2 ya da 3; başka değerde ValueError.
    ekspres: True ise taban ve ek kg toplamının yarısı eklenir.
    Ücretli ağırlık 30 kg'ı aşarsa ValueError('paket çok ağır') fırlatır.
    """
    if bolge not in _TABAN:
        raise ValueError('geçersiz bölge: ' + str(bolge))
    agirlik = paket.ucretli_agirlik
    if agirlik > _AGIRLIK_SINIRI:
        raise ValueError('paket çok ağır')
    ek_kg = 0
    if agirlik > 1:
        ek_kg = math.ceil(Decimal(repr(agirlik)) - 1)
    toplam = _TABAN[bolge] + ek_kg * _EK_KG[bolge]
    if ekspres:
        toplam += (toplam + 1) // 2
    return toplam
