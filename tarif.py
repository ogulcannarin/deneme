import argparse
from fractions import Fraction
from typing import Optional

from tarif_liste import birlestir, olcekle
from tarif_miktar import miktar_yaz
from tarif_oku import tarif_oku


class _HataliGiris(Exception):
    """Beklenen dosya veya tarif hatasını taşır; mesaj olarak gösterilir."""


def _ayristirici() -> argparse.ArgumentParser:
    """Komut satırı ayrıştırıcısını oluşturur.

    Dönüş: goster ve liste alt komutlarını içeren ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        prog='tarif.py',
        description='Yemek tariflerini ölçekle ve alışveriş listesi çıkar.',
    )
    alt = parser.add_subparsers(dest='komut', required=True, metavar='komut')
    goster = alt.add_parser('goster', help='bir tarifi göster')
    goster.add_argument('dosya')
    goster.add_argument('--kisi', default=None)
    liste = alt.add_parser('liste', help='tariflerden alışveriş listesi çıkar')
    liste.add_argument('dosyalar', nargs='+')
    liste.add_argument('--kisi', default=None)
    return parser


def _kisi_dogrula(parser: argparse.ArgumentParser, metin: str) -> int:
    """Komut satırındaki kişi sayısını doğrular.

    Parametreler: parser - hata için kullanılan ayrıştırıcı; metin - kullanıcının verdiği değer.
    Dönüş: pozitif tam sayı. Geçersizse çıkış kodu 2 ile kullanım hatası verir.
    """
    try:
        kisi = int(metin)
    except ValueError:
        kisi = 0
    if kisi <= 0:
        parser.error(f'kişi sayısı pozitif tam sayı olmalı: {metin}')
    return kisi


def _dosya_oku(yol: str) -> str:
    """Tarif dosyasını UTF-8 olarak okur.

    Parametreler: yol - dosya adı.
    Dönüş: dosya içeriği. Okunamazsa _HataliGiris fırlatır.
    """
    try:
        with open(yol, encoding='utf-8') as dosya:
            return dosya.read()
    except FileNotFoundError:
        raise _HataliGiris(f'dosya bulunamadı: {yol}') from None
    except UnicodeDecodeError:
        raise _HataliGiris(f'{yol}: dosya UTF-8 olarak okunamadı') from None
    except OSError as hata:
        raise _HataliGiris(f'{yol}: dosya okunamadı: {hata.strerror or hata}') from None


def _tarif_yukle(yol: str) -> dict:
    """Bir tarif dosyasını okuyup ayrıştırır.

    Parametreler: yol - tarif dosyasının adı.
    Dönüş: tarif sözlüğü. Dosya veya tarif hatalıysa _HataliGiris fırlatır.
    """
    metin = _dosya_oku(yol)
    try:
        return tarif_oku(metin)
    except ValueError as hata:
        raise _HataliGiris(f'{yol}: {hata}') from None


def _satir(miktar: Fraction, birim: str, ad: str) -> str:
    """Bir malzemeyi çıktı satırına dönüştürür.

    Parametreler: miktar - Fraction miktar; birim - birim metni (boş olabilir); ad - malzeme adı.
    Dönüş: '- <miktar> [<birim>] <ad>' biçiminde metin.
    """
    parca = miktar_yaz(miktar)
    if birim:
        parca = f'{parca} {birim}'
    return f'- {parca} {ad}'


def main(argv: Optional[list[str]] = None) -> None:
    """Programın giriş noktası.

    Parametreler: argv - komut satırı argümanları; None ise sys.argv kullanılır.
    Beklenen dosya veya tarif hatalarında mesaj yazılır ve program normal biçimde biter.
    Geçersiz kişi sayısında argparse çıkış kodu 2 kullanır.
    """
    parser = _ayristirici()
    args = parser.parse_args(argv)
    kisi: Optional[int] = None
    if args.kisi is not None:
        kisi = _kisi_dogrula(parser, args.kisi)
    try:
        if args.komut == 'goster':
            tarif = _tarif_yukle(args.dosya)
            if kisi is not None:
                tarif = olcekle(tarif, kisi)
            print(f"{tarif['ad']} ({tarif['kisi']} kişi)")
            for miktar, birim, ad in tarif['malzemeler']:
                print(_satir(miktar, birim, ad))
        else:
            tarifler = [_tarif_yukle(yol) for yol in args.dosyalar]
            if kisi is not None:
                tarifler = [olcekle(tarif, kisi) for tarif in tarifler]
            for miktar, birim, ad in birlestir(tarifler):
                print(_satir(miktar, birim, ad))
    except _HataliGiris as hata:
        print(hata)


if __name__ == '__main__':
    main()
