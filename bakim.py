import argparse
import sqlite3
from typing import Any

from bakim_db import BakimDB

VERITABANI_DOSYASI = 'bakim.db'


def _sayi(metin: str, alan: str) -> int:
    try:
        return int(metin)
    except ValueError:
        raise ValueError(f'{alan} tam sayı olmalı: {metin}') from None


def _durum_satiri(ad: str, kalan: int) -> str:
    if kalan > 0:
        return f'{ad}: {kalan} km kaldı'
    if kalan == 0:
        return f'{ad}: şimdi'
    return f'{ad}: {-kalan} km gecikti'


def _olustur_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='bakim.py', description='Araç periyodik bakım takibi')
    altkomutlar = parser.add_subparsers(dest='komut', required=True, metavar='komut')

    ekle = altkomutlar.add_parser('ekle', help='bakım tanımla')
    ekle.add_argument('ad')
    ekle.add_argument('aralik')

    yapildi = altkomutlar.add_parser('yapildi', help='bakım kaydet')
    yapildi.add_argument('ad')
    yapildi.add_argument('km')

    durum = altkomutlar.add_parser('durum', help='bakım durumlarını göster')
    durum.add_argument('km')

    gecmis = altkomutlar.add_parser('gecmis', help='bakım geçmişini göster')
    gecmis.add_argument('ad')
    return parser


def _calistir(args: argparse.Namespace) -> list[str]:
    with BakimDB(VERITABANI_DOSYASI) as db:
        if args.komut == 'ekle':
            aralik = _sayi(args.aralik, 'aralik')
            db.ekle(args.ad, aralik)
            return [f'eklendi: {args.ad}']
        if args.komut == 'yapildi':
            km = _sayi(args.km, 'km')
            db.yapildi(args.ad, km)
            return [f'kaydedildi: {args.ad} {km}']
        if args.komut == 'durum':
            km = _sayi(args.km, 'km')
            satirlar: list[dict[str, Any]] = db.durum(km)
            if not satirlar:
                return ['bakım yok']
            return [_durum_satiri(satir['ad'], satir['kalan']) for satir in satirlar]
        kayitlar = db.gecmis(args.ad)
        if not kayitlar:
            return ['kayıt yok']
        return [str(km) for km in kayitlar]


def main(argv: list[str] | None = None) -> None:
    parser = _olustur_parser()
    args = parser.parse_args(argv)
    try:
        satirlar = _calistir(args)
    except KeyError:
        print(f'bakım bulunamadı: {args.ad}')
        parser.exit(2)
    except ValueError as hata:
        print(str(hata))
        parser.exit(2)
    except (sqlite3.Error, OSError) as hata:
        print(f'veritabanı hatası: {hata}')
        parser.exit(2)
    for satir in satirlar:
        print(satir)


if __name__ == '__main__':
    main()
