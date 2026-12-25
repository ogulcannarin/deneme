from typing import Any


def _eşya_dogrula(eleman: Any) -> tuple[str, int]:
    if not isinstance(eleman, (tuple, list)) or len(eleman) != 2:
        raise ValueError('eşya (ad, ağırlık) ikilisi olmalı')
    ad, agirlik = eleman
    if isinstance(agirlik, bool) or not isinstance(agirlik, int):
        raise ValueError('ağırlık pozitif tam sayı olmalı')
    if agirlik <= 0:
        raise ValueError('ağırlık pozitif tam sayı olmalı')
    return ad, agirlik


def yerlestir(esyalar: list[tuple[str, int]], kapasite: int) -> list[dict[str, Any]]:
    if isinstance(kapasite, bool) or not isinstance(kapasite, int) or kapasite <= 0:
        raise ValueError('kapasite pozitif tam sayı olmalı')

    dogrulanmis: list[tuple[str, int]] = []
    for eleman in esyalar:
        ad, agirlik = _eşya_dogrula(eleman)
        if agirlik > kapasite:
            raise ValueError('eşya tek başına kapasiteyi aşıyor: ' + str(ad))
        dogrulanmis.append((ad, agirlik))

    sirali = sorted(dogrulanmis, key=lambda kayit: kayit[1], reverse=True)

    koliler: list[dict[str, Any]] = []
    for ad, agirlik in sirali:
        for koli in koliler:
            if koli['agirlik'] + agirlik <= kapasite:
                koli['esyalar'].append(ad)
                koli['agirlik'] += agirlik
                break
        else:
            koliler.append({'esyalar': [ad], 'agirlik': agirlik})
    return koliler
