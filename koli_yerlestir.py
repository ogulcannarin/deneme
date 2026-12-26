"""Eşyaları ağırlığa göre sıralayıp ilk sığan koliye yerleştiren hesap modülü."""


def _dogrula_kapasite(kapasite: object) -> int:
    if isinstance(kapasite, bool) or not isinstance(kapasite, int) or kapasite <= 0:
        raise ValueError("kapasite pozitif tam sayı olmalıdır")
    return kapasite


def yerlestir(esyalar: list[tuple[str, int]], kapasite: int) -> list[dict[str, object]]:
    """Eşyaları ağırdan hafife sıralayıp ilk sığan koliye koyar.

    Her koli {"esyalar": [ad, ...], "agirlik": toplam} biçimindedir.
    Geçersiz girdide ValueError yükseltir.
    """
    kapasite = _dogrula_kapasite(kapasite)
    kayitlar: list[tuple[str, int]] = []
    for esya in esyalar:
        try:
            ad, agirlik = esya
        except (TypeError, ValueError) as hata:
            raise ValueError("eşya (ad, ağırlık) ikilisi olmalıdır") from hata
        if isinstance(agirlik, bool) or not isinstance(agirlik, int) or agirlik <= 0:
            raise ValueError(f"ağırlık pozitif tam sayı olmalıdır: {ad}")
        if agirlik > kapasite:
            raise ValueError(f"eşya kapasiteyi aşıyor: {ad}")
        kayitlar.append((ad, agirlik))

    sirali = sorted(kayitlar, key=lambda kayit: kayit[1], reverse=True)

    icerikler: list[list[str]] = []
    toplamlar: list[int] = []
    for ad, agirlik in sirali:
        for indeks, toplam in enumerate(toplamlar):
            if toplam + agirlik <= kapasite:
                icerikler[indeks].append(ad)
                toplamlar[indeks] = toplam + agirlik
                break
        else:
            icerikler.append([ad])
            toplamlar.append(agirlik)

    return [
        {"esyalar": icerik, "agirlik": toplam}
        for icerik, toplam in zip(icerikler, toplamlar)
    ]
