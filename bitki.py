import argparse
import datetime
import sqlite3
from typing import Any

from bitki_db import BitkiDB, tarih_dogrula

VERITABANI_DOSYASI = 'bitkiler.db'


def olustur_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='bitki.py', description='Bitkilerinizi ne zaman sulayacağınızı takip eder.')
    alt = parser.add_subparsers(dest='komut', required=True, metavar='komut')

    ekle = alt.add_parser('ekle', help='bitki ekler')
    ekle.add_argument('ad')
    ekle.add_argument('aralik')
    ekle.add_argument('tarih')

    sula = alt.add_parser('sula', help='sulamayı kaydeder')
    sula.add_argument('ad')
    sula.add_argument('tarih')

    durum = alt.add_parser('durum', help='sulama durumunu gösterir')
    durum.add_argument('bugun')

    gecmis = alt.add_parser('gecmis', help='sulama geçmişini gösterir')
    gecmis.add_argument('ad')

    sil = alt.add_parser('sil', help='bitkiyi siler')
    sil.add_argument('ad')
    return parser


def _tam_sayi(parser: argparse.ArgumentParser, metin: str) -> int:
    try:
        return int(metin)
    except ValueError:
        parser.error('aralık tam sayı olmalı: {}'.format(metin))


def durum_satiri(ad: str, sonraki: str, bugun: datetime.date) -> str:
    fark = (datetime.date.fromisoformat(sonraki) - bugun).days
    if fark < 0:
        return '{}: {} gün gecikti'.format(ad, -fark)
    if fark == 0:
        return '{}: bugün'.format(ad)
    return '{}: {} gün sonra'.format(ad, fark)


def calistir(parser: argparse.ArgumentParser, db: BitkiDB, args: Any) -> None:
    komut = args.komut
    if komut == 'ekle':
        ad = args.ad.strip()
        aralik = _tam_sayi(parser, args.aralik)
        db.ekle(args.ad, aralik, args.tarih)
        print('eklendi: {}'.format(ad))
    elif komut == 'sula':
        ad = args.ad.strip()
        sonraki = db.sula(args.ad, args.tarih)
        print('sulandı: {}, sonraki: {}'.format(ad, sonraki))
    elif komut == 'durum':
        bugun = tarih_dogrula(args.bugun)
        satirlar = db.durum()
        if not satirlar:
            print('Bitki yok.')
        for ad, sonraki in satirlar:
            print(durum_satiri(ad, sonraki, bugun))
    elif komut == 'gecmis':
        for tarih in db.gecmis(args.ad):
            print(tarih)
    elif komut == 'sil':
        ad = args.ad.strip()
        db.sil(args.ad)
        print('silindi: {}'.format(ad))


def main() -> None:
    parser = olustur_parser()
    args = parser.parse_args()
    try:
        db = BitkiDB(VERITABANI_DOSYASI)
        calistir(parser, db, args)
    except KeyError:
        parser.error('bitki bulunamadı')
    except ValueError as hata:
        parser.error(str(hata))
    except sqlite3.Error as hata:
        parser.error('veritabanı hatası: {}'.format(hata))


if __name__ == '__main__':
    main()
