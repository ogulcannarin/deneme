import re

GUNLUK_NORMAL_DAKIKA = 480
GUN_DAKIKASI = 1440
_SAAT_RE = re.compile(r'([01][0-9]|2[0-3]):([0-5][0-9])')


def _dakika_cevir(saat):
    if not isinstance(saat, str) or _SAAT_RE.fullmatch(saat) is None:
        raise ValueError(f'geçersiz saat: {saat!r} (SS:DD bekleniyor)')
    parcalar = saat.split(':')
    return int(parcalar[0]) * 60 + int(parcalar[1])


def sure(baslangic, bitis, mola=0):
    bas = _dakika_cevir(baslangic)
    bit = _dakika_cevir(bitis)
    if isinstance(mola, bool) or not isinstance(mola, int):
        raise ValueError('mola tam sayı olmalı')
    if mola < 0:
        raise ValueError('mola negatif olamaz')
    if bas == bit:
        raise ValueError('başlangıç ve bitiş aynı olamaz')
    brut = bit - bas
    if brut < 0:
        brut += GUN_DAKIKASI
    if mola >= brut:
        raise ValueError('mola süreden kısa olmalı')
    return brut - mola


def yaz(dakika):
    if isinstance(dakika, bool) or not isinstance(dakika, int) or dakika < 0:
        raise ValueError('dakika negatif olmayan tam sayı olmalı')
    saat, dk = divmod(dakika, 60)
    return f'{saat}s {dk:02d}d'


def fazla_mesai(dakika):
    return max(0, dakika - GUNLUK_NORMAL_DAKIKA)
