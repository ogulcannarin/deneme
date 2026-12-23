"""Terminalde adam asmaca programı: python asmaca.py <kelime> [--can N]."""

import argparse
from typing import List, Optional, TextIO

from asmaca_oyun import Oyun


def _ayrica_olustur() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='asmaca.py', description='Terminalde adam asmaca oyunu.')
    parser.add_argument('kelime', help='tahmin edilecek kelime (yalnız a-z)')
    parser.add_argument('--can', default='6', help='başlangıç canı (varsayılan 6)')
    return parser


def _yaz(akis: Optional[TextIO], metin: str) -> None:
    if akis is None:
        print(metin)
    else:
        akis.write(metin + '\n')


def _satir_oku(girdi: Optional[TextIO]) -> Optional[str]:
    if girdi is None:
        try:
            return input()
        except EOFError:
            return None
    satir = girdi.readline()
    if satir == '':
        return None
    return satir


def _durum_satiri(oyun: Oyun) -> str:
    return f'{oyun.gorunum()} | can: {oyun.can}'


def main(
    argv: Optional[List[str]] = None,
    stdin: Optional[TextIO] = None,
    stdout: Optional[TextIO] = None,
) -> int:
    parser = _ayrica_olustur()
    args = parser.parse_args(argv)
    try:
        can = int(args.can)
    except ValueError:
        parser.error('--can bir tam sayı olmalı: ' + str(args.can))
    try:
        oyun = Oyun(args.kelime, can)
    except ValueError as hata:
        parser.error(str(hata))

    _yaz(stdout, _durum_satiri(oyun))
    while True:
        satir = _satir_oku(stdin)
        if satir is None:
            _yaz(stdout, 'oyun yarıda kaldı')
            return 0
        harf = satir.strip()
        if harf == '':
            continue
        try:
            oyun.tahmin(harf)
        except ValueError as hata:
            _yaz(stdout, 'hata: ' + str(hata))
            _yaz(stdout, _durum_satiri(oyun))
            continue
        _yaz(stdout, _durum_satiri(oyun))
        durum = oyun.durum()
        if durum == 'kazandı':
            _yaz(stdout, 'kazandın')
            return 0
        if durum == 'kaybetti':
            _yaz(stdout, 'kaybettin, kelime: ' + args.kelime)
            return 0


if __name__ == '__main__':
    main()
