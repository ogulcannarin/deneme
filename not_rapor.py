import math

from sinif import Sinif

BOS_SINIF_METNI: str = 'Sınıfta öğrenci yok.'


def rapor_metni(sinif: Sinif) -> str:
    satirlar = sinif.siralama()
    if not satirlar:
        return BOS_SINIF_METNI
    metin_satirlari: list[str] = []
    ham_degerler: list[float] = []
    for sira, (numara, ad, ortalama, harf) in enumerate(satirlar, start=1):
        metin_satirlari.append(f'{sira}. {numara} {ad} {ortalama:.2f} {harf}')
        ham_degerler.append(sinif.ham_ortalama(numara))
    sinif_ortalamasi = math.fsum(ham_degerler) / len(ham_degerler)
    metin_satirlari.append(f'Sınıf ortalaması: {sinif_ortalamasi:.2f}')
    return '\n'.join(metin_satirlari)
