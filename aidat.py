import argparse
import re

from aidat_kayit import AidatBelirlenmemis, DaireBulunamadi, Kayit

VERI_DOSYASI = 'aidat.json'
_TAM_SAYI = re.compile(r'[+-]?[0-9]+')


def _tam_sayi(metin: str) -> int:
    if _TAM_SAYI.fullmatch(metin) is None:
        raise ValueError('tam sayi bekleniyor: ' + metin)
    return int(metin)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='aidat.py', description='Apartman aidat takip programi')
    altlar = parser.add_subparsers(dest='komut', required=True, metavar='komut')
    daire = altlar.add_parser('daire')
    daire.add_argument('no')
    aidat = altlar.add_parser('aidat')
    aidat.add_argument('ay')
    aidat.add_argument('tutar')
    ode = altlar.add_parser('ode')
    ode.add_argument('no')
    ode.add_argument('ay')
    ode.add_argument('tutar')
    borc = altlar.add_parser('borc')
    borc.add_argument('no')
    ozet = altlar.add_parser('ozet')
    ozet.add_argument('ay')
    return parser


def _calistir(kayit: Kayit, args: argparse.Namespace) -> None:
    komut = args.komut
    if komut == 'daire':
        no = _tam_sayi(args.no)
        kayit.daire_ekle(no)
        print(f'daire eklendi: {no}')
    elif komut == 'aidat':
        tutar = _tam_sayi(args.tutar)
        kayit.aidat_belirle(args.ay, tutar)
        print(f'aidat: {args.ay} {tutar} TL')
    elif komut == 'ode':
        no = _tam_sayi(args.no)
        tutar = _tam_sayi(args.tutar)
        kalan = kayit.ode(no, args.ay, tutar)
        if kalan == 0:
            print(f'ödendi: {args.ay}')
        else:
            print(f'kalan: {kalan} TL')
    elif komut == 'borc':
        no = _tam_sayi(args.no)
        liste = kayit.borc(no)
        if not liste:
            print('Borç yok.')
        else:
            toplam = 0
            for ay, kalan in liste:
                print(f'{ay}: {kalan} TL')
                toplam += kalan
            print(f'toplam: {toplam} TL')
    elif komut == 'ozet':
        toplanan, kalan = kayit.ozet(args.ay)
        print(f'toplanan: {toplanan} TL')
        print(f'kalan: {kalan} TL')


def _mesaj(hata: Exception) -> str:
    if hata.args and isinstance(hata.args[0], str):
        return hata.args[0]
    return 'gecersiz islem'


def main() -> None:
    parser = _parser()
    args = parser.parse_args()
    try:
        kayit = Kayit(VERI_DOSYASI)
        _calistir(kayit, args)
    except DaireBulunamadi:
        parser.error('daire bulunamadı')
    except AidatBelirlenmemis:
        parser.error('aidat belirlenmemiş')
    except (ValueError, KeyError, OSError) as hata:
        parser.error(_mesaj(hata))


if __name__ == '__main__':
    main()
