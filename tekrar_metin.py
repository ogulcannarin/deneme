from __future__ import annotations

from tekrar_kural import Kural

GUN_ADLARI: tuple = (
    'pazartesi',
    'salı',
    'çarşamba',
    'perşembe',
    'cuma',
    'cumartesi',
    'pazar',
)


def _temel_metin(kural: Kural) -> str:
    if kural.tur == 'gun':
        if kural.aralik == 1:
            return 'her gün'
        return 'her ' + str(kural.aralik) + ' günde bir'
    if kural.tur == 'hafta':
        if kural.aralik == 1:
            return 'her hafta'
        return 'her ' + str(kural.aralik) + ' haftada bir'
    if kural.aralik == 1:
        return 'her ay'
    return 'her ' + str(kural.aralik) + ' ayda bir'


def anlat(kural: Kural) -> str:
    metin = _temel_metin(kural)
    if kural.gunler:
        adlar = ', '.join(GUN_ADLARI[g] for g in kural.gunler)
        metin = metin + ': ' + adlar
    if kural.bitis is not None:
        metin = metin + ', ' + kural.bitis.isoformat() + ' tarihine kadar'
    if kural.adet is not None:
        metin = metin + ', ' + str(kural.adet) + ' kez'
    return metin
