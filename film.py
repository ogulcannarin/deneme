import argparse
import math
import sqlite3
from typing import Optional

from film_db import FilmDB

VERITABANI_YOLU = 'filmler.db'
FILM_BULUNAMADI = 'film bulunamadı'


def _sonlu_ondalik(metin: str) -> float:
    try:
        deger = float(metin)
    except ValueError:
        raise argparse.ArgumentTypeError('geçerli bir sayı girin')
    if not math.isfinite(deger):
        raise argparse.ArgumentTypeError('geçerli bir sayı girin')
    return deger


def _parser() -> argparse.ArgumentParser:
    ana = argparse.ArgumentParser(prog='film.py', description='İzlediğiniz filmleri puanlayın.')
    alt = ana.add_subparsers(dest='komut', required=True, metavar='komut')

    ekle = alt.add_parser('ekle', help='film ekle')
    ekle.add_argument('ad')
    ekle.add_argument('yil', type=int)

    puanla = alt.add_parser('puanla', help='filme puan ver')
    puanla.add_argument('ad')
    puanla.add_argument('yil', type=int)
    puanla.add_argument('puan', type=int)

    liste = alt.add_parser('liste', help='filmleri listele')
    liste.add_argument('--en-az', type=_sonlu_ondalik, default=None, dest='en_az')

    sil = alt.add_parser('sil', help='film sil')
    sil.add_argument('ad')
    sil.add_argument('yil', type=int)
    return ana


def _calistir(db: FilmDB, args: argparse.Namespace) -> None:
    if args.komut == 'ekle':
        ad = args.ad.strip()
        db.ekle(args.ad, args.yil)
        print(f'eklendi: {ad} ({args.yil})')
    elif args.komut == 'puanla':
        goruntu, ort = db.puanla(args.ad, args.yil, args.puan)
        if ort is None:
            print(f'{goruntu} ({args.yil}): -')
        else:
            print(f'{goruntu} ({args.yil}): {ort:.1f}')
    elif args.komut == 'liste':
        kayitlar = db.liste()
        if args.en_az is not None:
            esik: float = args.en_az
            kayitlar = [k for k in kayitlar if k[2] is not None and k[2] >= esik]
        if not kayitlar:
            print('Film yok.')
            return
        for ad, yil, ort_k, sayi in kayitlar:
            if ort_k is None:
                print(f'- {ad} ({yil})')
            else:
                print(f'{ort_k:.1f} {ad} ({yil}) [{sayi} puan]')
    elif args.komut == 'sil':
        goruntu = db.sil(args.ad, args.yil)
        print(f'silindi: {goruntu} ({args.yil})')


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    try:
        db = FilmDB(VERITABANI_YOLU)
    except sqlite3.Error as hata:
        parser.error(f'veritabanı açılamadı: {hata}')
    try:
        _calistir(db, args)
    except KeyError:
        parser.error(FILM_BULUNAMADI)
    except ValueError as hata:
        parser.error(str(hata))
    except sqlite3.Error as hata:
        parser.error(f'veritabanı hatası: {hata}')
    finally:
        db.close()


if __name__ == '__main__':
    main()
