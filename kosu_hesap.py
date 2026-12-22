'''Koşu hesaplamaları: süre, tempo, özet ve girdi doğrulama.'''
import re
from datetime import date
from decimal import Decimal, ROUND_FLOOR
from typing import Any

_RAKAMLAR = re.compile(r'[0-9]+')
_TARIH = re.compile(r'[0-9]{4}-[0-9]{2}-[0-9]{2}')
_AY = re.compile(r'[0-9]{4}-[0-9]{2}')
_MESAFE = re.compile(r'[0-9]+(\.[0-9]{1,2})?')
_IKI_ONDALIK = Decimal('0.01')


def sure_saniye(metin: str) -> int:
    if not isinstance(metin, str):
        raise ValueError('geçersiz süre: metin bekleniyor')
    parcalar = metin.split(':')
    if len(parcalar) not in (2, 3):
        raise ValueError(f'geçersiz süre: {metin}')
    if not all(_RAKAMLAR.fullmatch(p) for p in parcalar):
        raise ValueError(f'geçersiz süre: {metin}')
    sayilar = [int(p) for p in parcalar]
    if len(sayilar) == 2:
        sayilar.insert(0, 0)
    saat, dakika, saniye = sayilar
    if dakika >= 60 or saniye >= 60:
        raise ValueError(f'geçersiz süre: dakika ve saniye 60dan küçük olmalı: {metin}')
    toplam = saat * 3600 + dakika * 60 + saniye
    if toplam <= 0:
        raise ValueError(f'geçersiz süre: sıfır olamaz: {metin}')
    return toplam


def sure_yazi(saniye: int) -> str:
    s = int(saniye)
    if s < 3600:
        dakika, sn = divmod(s, 60)
        return f'{dakika}:{sn:02d}'
    saat, kalan = divmod(s, 3600)
    dakika, sn = divmod(kalan, 60)
    return f'{saat}:{dakika:02d}:{sn:02d}'


def tempo_saniye(km: Any, saniye: Any) -> int:
    '''Kilometre başına saniye, küsurat aşağı atılmış tam sayı olarak.'''
    mesafe = Decimal(str(km))
    if mesafe <= 0:
        raise ValueError('geçersiz mesafe: sıfırdan büyük olmalı')
    sure = Decimal(str(saniye))
    return int((sure / mesafe).to_integral_value(rounding=ROUND_FLOOR))


def tempo(km: Any, saniye: Any) -> str:
    km_basina = tempo_saniye(km, saniye)
    return f'{km_basina // 60}:{km_basina % 60:02d}'


def ozet(kosular: list[dict[str, Any]]) -> dict[str, Any]:
    adet = 0
    toplam_km = Decimal(0)
    toplam_saniye = 0
    for kosu in kosular:
        toplam_km += Decimal(str(kosu['km']))
        toplam_saniye += int(kosu['saniye'])
        adet += 1
    ortalama: str | None = None
    if adet > 0 and toplam_km > 0:
        ortalama = tempo(toplam_km, toplam_saniye)
    return {
        'adet': adet,
        'toplam_km': float(toplam_km),
        'toplam_saniye': toplam_saniye,
        'ortalama_tempo': ortalama,
    }


def tarih_dogrula(metin: str) -> str:
    if not isinstance(metin, str) or _TARIH.fullmatch(metin) is None:
        raise ValueError(f'geçersiz tarih: {metin} (YYYY-MM-DD olmalı)')
    try:
        date.fromisoformat(metin)
    except ValueError:
        raise ValueError(f'geçersiz tarih: {metin}') from None
    return metin


def mesafe_coz(metin: str) -> Decimal:
    if not isinstance(metin, str):
        raise ValueError('geçersiz mesafe')
    temiz = metin.strip().replace(',', '.')
    if _MESAFE.fullmatch(temiz) is None:
        raise ValueError(f'geçersiz mesafe: {metin}')
    deger = Decimal(temiz)
    if deger <= 0:
        raise ValueError(f'geçersiz mesafe: {metin}')
    return deger.quantize(_IKI_ONDALIK)


def ay_dogrula(metin: str) -> str:
    if not isinstance(metin, str) or _AY.fullmatch(metin) is None:
        raise ValueError(f'geçersiz ay: {metin} (YYYY-MM olmalı)')
    ay = int(metin[5:7])
    if not 1 <= ay <= 12:
        raise ValueError(f'geçersiz ay: {metin} (YYYY-MM olmalı)')
    return metin
