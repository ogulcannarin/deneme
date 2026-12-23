from typing import Any

from fatura_kalem import Kalem, _tam_sayi_mi


def hesapla(kalemler: Any, indirim: int = 0) -> dict[str, Any]:
    if not _tam_sayi_mi(indirim) or not 0 <= indirim <= 100:
        raise ValueError('indirim 0 ile 100 arasında tam sayı olmalı')
    if not isinstance(kalemler, (list, tuple)) or len(kalemler) == 0:
        raise ValueError('kalem listesi boş olamaz')

    ara_toplam = 0
    toplam_indirim = 0
    oran_tutarlari: dict[int, int] = {}
    for kalem in kalemler:
        if not isinstance(kalem, Kalem):
            raise ValueError('kalem listesi yalnız Kalem örnekleri içermeli')
        tutar = kalem.tutar
        kalem_indirimi = tutar * indirim // 100
        ara_toplam += tutar
        toplam_indirim += kalem_indirimi
        oran_tutarlari[kalem.kdv] = oran_tutarlari.get(kalem.kdv, 0) + tutar - kalem_indirimi

    kdv: dict[int, int] = {}
    for oran in sorted(oran_tutarlari):
        kdv[oran] = (oran_tutarlari[oran] * oran + 50) // 100

    genel_toplam = ara_toplam - toplam_indirim + sum(kdv.values())
    return {
        'ara_toplam': ara_toplam,
        'indirim': toplam_indirim,
        'kdv': kdv,
        'genel_toplam': genel_toplam,
    }
