'''Satır tabanlı hesap makinesi; değişkenleri degiskenler.json dosyasında saklar.'''

import argparse
import json
from pathlib import Path
from typing import Dict, Optional, Tuple, Union

from ifade import ad_gecerli, bicimle, hesapla

KAYIT_DOSYASI = Path('degiskenler.json')
Sayi = Union[int, float]
Sozluk = Dict[str, Sayi]


def _ondalik_tipi(metin: str) -> int:
    try:
        deger = int(metin)
    except ValueError:
        raise argparse.ArgumentTypeError('--ondalik tam sayı olmalı (0-10)') from None
    if not 0 <= deger <= 10:
        raise argparse.ArgumentTypeError('--ondalik 0-10 arasında olmalı')
    return deger


def _sayi_mi(deger: object) -> bool:
    return isinstance(deger, (int, float)) and not isinstance(deger, bool)


def _kaydi_oku(parser: argparse.ArgumentParser) -> Sozluk:
    if not KAYIT_DOSYASI.exists():
        return {}
    try:
        icerik = json.loads(KAYIT_DOSYASI.read_text(encoding='utf-8'))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        parser.error('kayıt dosyası okunamadı: ' + str(KAYIT_DOSYASI))
    if not isinstance(icerik, dict) or not all(
        isinstance(ad, str) and _sayi_mi(deger) for ad, deger in icerik.items()
    ):
        parser.error('kayıt dosyası okunamadı: beklenmeyen içerik')
    return dict(icerik)


def _kaydet(degiskenler: Sozluk) -> bool:
    gecici = KAYIT_DOSYASI.with_name(KAYIT_DOSYASI.name + '.tmp')
    try:
        gecici.write_text(json.dumps(degiskenler, ensure_ascii=False, indent=2), encoding='utf-8')
        gecici.replace(KAYIT_DOSYASI)
    except OSError:
        return False
    return True


def _islem(satir: str, degiskenler: Sozluk, ondalik: int) -> Tuple[Optional[Sozluk], str]:
    if satir == 'liste':
        if not degiskenler:
            return None, 'Değişken yok.'
        satirlar = [ad + ' = ' + bicimle(degiskenler[ad], ondalik) for ad in sorted(degiskenler)]
        return None, '\n'.join(satirlar)

    parcalar = satir.split(maxsplit=1)
    if len(parcalar) == 2 and parcalar[0] == 'sil' and not parcalar[1].startswith('='):
        ad = parcalar[1].strip()
        if ad not in degiskenler:
            raise KeyError(ad)
        yeni = dict(degiskenler)
        del yeni[ad]
        return yeni, ad + ' silindi'

    if '=' in satir:
        sol, sag = satir.split('=', 1)
        ad = sol.strip()
        if not ad_gecerli(ad):
            raise ValueError('geçersiz değişken adı')
        deger = hesapla(sag, degiskenler)
        yeni = dict(degiskenler)
        yeni[ad] = deger
        return yeni, ad + ' = ' + bicimle(deger, ondalik)

    return None, bicimle(hesapla(satir, degiskenler), ondalik)


def _satir_isle(satir: str, degiskenler: Sozluk, ondalik: int) -> Tuple[Optional[Sozluk], str]:
    try:
        return _islem(satir, degiskenler, ondalik)
    except KeyError as hata:
        return None, 'hata: tanımsız değişken: ' + str(hata.args[0])
    except ZeroDivisionError:
        return None, 'hata: sıfıra bölme'
    except ValueError:
        return None, 'hata: geçersiz ifade'


def main() -> None:
    parser = argparse.ArgumentParser(description='Satır tabanlı hesap makinesi.')
    parser.add_argument(
        '--ondalik',
        type=_ondalik_tipi,
        default=2,
        help='gösterilecek ondalık hane sayısı (0-10, varsayılan 2)',
    )
    args = parser.parse_args()
    ondalik: int = args.ondalik
    degiskenler = _kaydi_oku(parser)

    while True:
        try:
            satir = input()
        except EOFError:
            break
        satir = satir.strip()
        if not satir:
            continue
        if satir == 'cik':
            break
        yeni, cikti = _satir_isle(satir, degiskenler, ondalik)
        if yeni is not None:
            if _kaydet(yeni):
                degiskenler = yeni
            else:
                cikti = 'hata: kayıt dosyası yazılamadı'
        print(cikti)


if __name__ == '__main__':
    main()
