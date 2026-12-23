from typing import Any

from fatura_hesap import hesapla
from fatura_kalem import Kalem


def _tl(kurus: int) -> str:
    isaret = '-' if kurus < 0 else ''
    lira, kurus_kismi = divmod(abs(kurus), 100)
    lira_metin = f'{lira:,}'.replace(',', '.')
    return f'{isaret}{lira_metin},{kurus_kismi:02d} TL'


def yaz(kalemler: Any, indirim: int = 0) -> str:
    sonuc = hesapla(kalemler, indirim)
    satirlar: list[str] = []
    for kalem in kalemler:
        if not isinstance(kalem, Kalem):
            raise ValueError('kalem listesi yalnız Kalem örnekleri içermeli')
        satirlar.append(f'{kalem.ad} x{kalem.adet} {_tl(kalem.tutar)}')

    ara_toplam = sonuc['ara_toplam']
    satirlar.append(f'Ara toplam: {_tl(ara_toplam)}')

    indirim_tutari = sonuc['indirim']
    if indirim > 0 and indirim_tutari > 0:
        satirlar.append(f'İndirim (%{indirim}): -{_tl(indirim_tutari)}')

    kdv_sozlugu: dict[int, int] = sonuc['kdv']
    for oran in sorted(kdv_sozlugu):
        satirlar.append(f'KDV %{oran}: {_tl(kdv_sozlugu[oran])}')

    genel_toplam = sonuc['genel_toplam']
    satirlar.append(f'Genel toplam: {_tl(genel_toplam)}')
    return '\n'.join(satirlar)
