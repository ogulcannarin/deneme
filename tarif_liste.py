from fractions import Fraction


def _kisi_dogrula(kisi: object) -> int:
    if isinstance(kisi, bool) or not isinstance(kisi, int) or kisi <= 0:
        raise ValueError(f'kişi sayısı pozitif tam sayı olmalı: {kisi!r}')
    return kisi


def olcekle(tarif: dict, kisi: int) -> dict:
    yeni_kisi = _kisi_dogrula(kisi)
    eski_kisi = _kisi_dogrula(tarif['kisi'])
    oran = Fraction(yeni_kisi, eski_kisi)
    malzemeler = [(miktar * oran, birim, ad) for miktar, birim, ad in tarif['malzemeler']]
    return {'ad': tarif['ad'], 'kisi': yeni_kisi, 'malzemeler': malzemeler}


def birlestir(tarifler: list[dict]) -> list[tuple[Fraction, str, str]]:
    toplam: dict[tuple[str, str], list] = {}
    for tarif in tarifler:
        for miktar, birim, ad in tarif['malzemeler']:
            anahtar = (ad.lower(), birim.lower())
            if anahtar in toplam:
                toplam[anahtar][0] += miktar
            else:
                toplam[anahtar] = [Fraction(miktar), birim, ad]
    sonuc = [(kayit[0], kayit[1], kayit[2]) for kayit in toplam.values()]
    sonuc.sort(key=lambda satir: (satir[2].lower(), satir[1].lower()))
    return sonuc
