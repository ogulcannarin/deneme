import argparse
import os
import sqlite3
from typing import Any

from hediye_db import ButceYetersizError, HediyeDB

DB_ADI = 'hediye.db'


class CliHata(Exception):
    '''Kullanıcıya gösterilecek, beklenen bir hata.'''

    def __init__(self, mesaj: str) -> None:
        super().__init__(mesaj)
        self.mesaj = mesaj


def tam_sayi_cevir(metin: str, alan: str) -> int:
    try:
        if '_' in metin:
            raise ValueError(metin)
        return int(metin)
    except ValueError:
        raise CliHata(f'{alan} tam sayı olmalı: {metin}') from None


def parser_olustur() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='hediye.py', description='Hediye fikirleri ve bütçe takibi'
    )
    komutlar: Any = parser.add_subparsers(
        dest='komut', metavar='komut', required=True
    )

    kisi_p = komutlar.add_parser('kisi', help='kişi ekle')
    kisi_p.add_argument('ad')
    kisi_p.add_argument('butce')

    fikir_p = komutlar.add_parser('fikir', help='hediye fikri ekle')
    fikir_p.add_argument('ad')
    fikir_p.add_argument('hediye')
    fikir_p.add_argument('fiyat')

    al_p = komutlar.add_parser('al', help='hediyeyi alındı yap')
    al_p.add_argument('no')

    sil_p = komutlar.add_parser('sil', help='alınmamış fikri sil')
    sil_p.add_argument('no')

    liste_p = komutlar.add_parser('liste', help='kişinin fikirlerini listele')
    liste_p.add_argument('ad')
    return parser


def komut_calistir(db: HediyeDB, args: argparse.Namespace) -> list[str]:
    komut = str(args.komut)

    if komut == 'kisi':
        butce = tam_sayi_cevir(str(args.butce), 'bütçe')
        try:
            db.kisi_ekle(str(args.ad), butce)
        except ValueError:
            raise CliHata(
                'kişi eklenemedi: ad boş, bütçe geçersiz ya da kişi zaten var'
            ) from None
        return [f'eklendi: {args.ad}, bütçe {butce} TL']

    if komut == 'fikir':
        fiyat = tam_sayi_cevir(str(args.fiyat), 'fiyat')
        try:
            no = db.fikir_ekle(str(args.ad), str(args.hediye), fiyat)
        except KeyError:
            raise CliHata('kişi bulunamadı') from None
        except ValueError:
            raise CliHata('fikir eklenemedi: hediye boş ya da fiyat geçersiz') from None
        return [f'{no}. {args.hediye} ({fiyat} TL)']

    if komut == 'al':
        no = tam_sayi_cevir(str(args.no), 'fikir numarası')
        try:
            kalan = db.al(no)
        except KeyError:
            raise CliHata('fikir bulunamadı') from None
        except ButceYetersizError:
            raise CliHata('bütçe yetersiz') from None
        except ValueError:
            raise CliHata('fikir zaten alınmış') from None
        return [f'alındı, kalan: {kalan} TL']

    if komut == 'sil':
        no = tam_sayi_cevir(str(args.no), 'fikir numarası')
        try:
            db.sil(no)
        except KeyError:
            raise CliHata('fikir bulunamadı') from None
        except ValueError:
            raise CliHata('alınmış fikir silinemez') from None
        return [f'silindi: {no}']

    if komut == 'liste':
        ad = str(args.ad)
        try:
            kayitlar = db.liste(ad)
            kalan = db.kalan(ad)
        except KeyError:
            raise CliHata('kişi bulunamadı') from None
        satirlar: list[str] = []
        for no, hediye, fiyat, alindi in kayitlar:
            isaret = '[x]' if alindi else '[ ]'
            satirlar.append(f'{isaret} {no}. {hediye} ({fiyat} TL)')
        satirlar.append(f'kalan: {kalan} TL')
        return satirlar

    raise CliHata('bilinmeyen komut')


def main() -> None:
    parser = parser_olustur()
    args = parser.parse_args()
    satirlar: list[str] = []
    try:
        db = HediyeDB(os.path.join(os.getcwd(), DB_ADI))
        satirlar = komut_calistir(db, args)
    except CliHata as hata:
        parser.error(hata.mesaj)
    except sqlite3.Error:
        parser.error('veritabanı hatası')
    for satir in satirlar:
        print(satir)


if __name__ == '__main__':
    main()
