import re
from fractions import Fraction

from tarif_miktar import miktar_oku

_KISI = re.compile(r'(?:kişi|kisi)\s*:\s*(.*)')
_KISI_SAYI = re.compile(r'[0-9]+')


def tarif_oku(metin: str) -> dict:
    if not isinstance(metin, str):
        raise ValueError('tarif metni yazı olmalı')
    satirlar: list[tuple[int, str]] = []
    for no, ham in enumerate(metin.splitlines(), start=1):
        temiz = ham.strip()
        if temiz:
            satirlar.append((no, temiz))
    if not satirlar:
        raise ValueError('tarif boş')
    no, baslik = satirlar[0]
    if not baslik.startswith('#'):
        raise ValueError(f'satır {no}: ilk satır # ile başlayan tarif adı olmalı')
    ad = baslik[1:].strip()
    if not ad:
        raise ValueError(f'satır {no}: tarif adı boş')
    if len(satirlar) < 2:
        raise ValueError('kişi satırı eksik')
    kisi_no, kisi_satiri = satirlar[1]
    kisi = _kisi_oku(kisi_no, kisi_satiri)
    malzemeler = [_malzeme_oku(satir_no, satir) for satir_no, satir in satirlar[2:]]
    return {'ad': ad, 'kisi': kisi, 'malzemeler': malzemeler}


def _kisi_oku(no: int, satir: str) -> int:
    eslesme = _KISI.fullmatch(satir)
    if eslesme is None:
        raise ValueError(f'satır {no}: kişi satırı kişi: <sayı> biçiminde olmalı')
    deger = eslesme.group(1).strip()
    if _KISI_SAYI.fullmatch(deger) is None or int(deger) <= 0:
        raise ValueError(f'satır {no}: kişi sayısı pozitif tam sayı olmalı: {deger}')
    return int(deger)


def _malzeme_oku(no: int, satir: str) -> tuple[Fraction, str, str]:
    parcalar = [p.strip() for p in satir.split('|')]
    if len(parcalar) != 3:
        raise ValueError(f'satır {no}: malzeme satırı miktar | birim | malzeme biçiminde olmalı')
    miktar_metni, birim, ad = parcalar
    if not ad:
        raise ValueError(f'satır {no}: malzeme adı boş')
    try:
        miktar = miktar_oku(miktar_metni)
    except ValueError as hata:
        raise ValueError(f'satır {no}: {hata}') from hata
    return (miktar, birim, ad)
