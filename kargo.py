import os
from typing import Optional, Sequence, TextIO

from kargo_paket import Paket
from kargo_sehir import bolge_bul
from kargo_tarife import ucret

_EKSPRES_BAYRAK = '--ekspres'
_OLCU_SAYISI = 4


def _sayi(metin: str) -> float:
    """Metni sayıya çevirir; ondalık ayraç olarak virgül kabul eder.

    Birden fazla virgül varsa ValueError fırlatır.
    """
    if metin.count(',') > 1:
        raise ValueError('geçersiz ölçü')
    return float(metin.replace(',', '.'))


def _hata(err: TextIO, mesaj: str) -> None:
    """Hata mesajını hata akışına yazar."""
    print(mesaj, file=err)


def main(argv: Sequence[str], out: Optional[TextIO] = None, err: Optional[TextIO] = None) -> int:
    """Komut satırı girişini işler ve kargo ücretini yazar.

    argv: şehir, en, boy, yükseklik, kg ve isteğe bağlı --ekspres.
    out: sonuç satırlarının yazılacağı akış (varsayılan stdout).
    err: hata mesajlarının yazılacağı akış (varsayılan stderr).
    Dönüş: başarıda 0, hatalı girişte 2.
    """
    if out is None:
        out = os.fdopen(1, 'w', encoding='utf-8', closefd=False)
    if err is None:
        err = os.fdopen(2, 'w', encoding='utf-8', closefd=False)

    args = list(argv)
    ekspres = False
    if args and args[-1] == _EKSPRES_BAYRAK:
        ekspres = True
        args = args[:-1]

    if len(args) < 1 + _OLCU_SAYISI:
        _hata(err, 'eksik argüman')
        return 2
    if len(args) > 1 + _OLCU_SAYISI:
        _hata(err, 'fazla argüman')
        return 2

    sehir = args[0]
    try:
        bolge = bolge_bul(sehir)
    except KeyError:
        _hata(err, 'bilinmeyen şehir: ' + sehir)
        return 2

    try:
        en, boy, yukseklik, kg = [_sayi(a) for a in args[1:]]
        paket = Paket(en, boy, yukseklik, kg)
    except ValueError:
        _hata(err, 'geçersiz ölçü')
        return 2

    try:
        kuruş = ucret(paket, bolge, ekspres=ekspres)
    except ValueError as hata:
        _hata(err, str(hata))
        return 2

    tl, kr = divmod(kuruş, 100)
    ucret_metin = str(tl) + '.' + ('%02d' % kr) + ' TL'
    if ekspres:
        ucret_metin = ucret_metin + ' (ekspres)'

    print('Bölge: ' + str(bolge), file=out)
    print('Desi: ' + ('%.2f' % paket.desi), file=out)
    print('Ücretli ağırlık: ' + ('%.2f' % paket.ucretli_agirlik) + ' kg', file=out)
    print('Ücret: ' + ucret_metin, file=out)
    return 0
